"""Acceptance checks for the Phase 1 additions. Run with numpy, scipy and Pillow installed."""
import base64, concurrent.futures, hashlib,json,math,tempfile,time,sqlite3
from pathlib import Path
from collections import Counter
from http.server import ThreadingHTTPServer
from threading import Thread
from urllib.request import Request,build_opener,HTTPCookieProcessor
from urllib.error import HTTPError
from http.cookiejar import CookieJar
import numpy as np
from PIL import Image
from scipy.ndimage import label
import server as s
from integrity import verify
root=Path(__file__).resolve().parent
def check(condition,detail):
    if not condition:raise AssertionError(detail)
    print('PASS',detail,flush=True)
count=verify(root);reg=s.REG;atlas=Image.open(root/'assets/vault.png')
for k,e in reg['assets'].items():
    x,y,w,h=e['rect'];im=Image.open(root/'assets'/'sprites'/(k+'.png'))
    assert im.tobytes()==atlas.crop((x,y,x+w,y+h)).tobytes(),k
check(count==len(reg['assets']),f'{count} immutable-source crops match their packed RGBA bytes')
expected={'walker':range(1,5),'peck':range(4),'sheep':range(4),'dog':range(4),'ripple':range(7),'leafdrift':range(6),'rain':range(8)}
for name,ids in expected.items():
    seq=[reg['assets'][name+str(i)] for i in ids];assert len(set(e['sha256'] for e in seq))==len(seq)
check(True,'seven ambient, actor and water sequences contain distinct actual frames')
t=np.frombuffer(s.T,np.uint8).reshape(s.H,s.W);p=np.frombuffer(s.P,np.uint8).reshape(t.shape)
walk=~np.isin(t,[8,9,16,22,27])
for x,y in s.CATALOG.solids:
    if not s.walkable(x+.5,y+.5):walk[y,x]=False
b=s.CATALOG.village
for y in range(b['y']-34,b['y']+35):
    for x in range(b['x']-40,b['x']+41):
        if not s.walkable(x+.5,y+.5):walk[y,x]=False
components,_=label(walk);main=components[b['y'],b['x']]
check(main!=0 and all(components[q['y'],q['x']]==main for q in s.WORLD['places'] if q.get('accessMode')!='sea') and all(components[q['y'],q['x']]>0 for q in s.WORLD['places']),'all mainland terminals share a foot component and island terminals have traversable land')
for i in range(9):
    assert label(p//4==i)[1]==1
    q=s.WORLD['realms'][i];assert p[q['y'],q['x']]//4==i
check(True,'all nine territories are contiguous and contain their canonical capitals')
check(all(np.isin(edge,[8,9]).all() for edge in [t[0,:],t[-1,:],t[:,0],t[:,-1]]),'all perimeter tiles are impassable mountains')
parcels=int((components==main).reshape(s.H//8,8,s.W//8,8).all(axis=(1,3)).sum())
check(parcels>50000,f'{parcels:,} eight-tile squares pass the historical static-plus-benchmark footprint check; full continental result is in world-audit.json')
settle=Counter(q['kind'] for q in s.WORLD['places'])
check(settle=={'capital':9,'city':9,'village':18,'town':9,'border fort':9,'ferry landing':7},'9 capitals, 9 regional cities, 9 towns, 18 villages, 9 border forts, 7 ferry landings')
check(all(q['buildings'] for q in s.WORLD['places'] if q['kind']=='border fort'),'every border fort has at least one structure')
roads=s.WORLD['services'];seen={0}
for step in range(len(s.WORLD['places'])):
    for r in roads:
        if r['a'] in seen or r['b'] in seen:seen.update((r['a'],r['b']))
check(len(seen)==len(s.WORLD['places']) and sum(r['kind']=='ferry' for r in roads)==5,'all service stops connected, including two lake and three maritime ferries')
water_x=b['x']+13;bank_y=b['y']+3
check(any(t[bank_y,water_x-4:water_x+5]==5) and any(o['asset']=='footbridge' for o in b['props']),'the village bridge spans a simulated river crossing')
check(all(s.walkable(x+.5,bank_y+.5) for x in range(b['x']+8,b['x']+20)),'both banks and the full bridge deck can be crossed on foot')
check(int(np.sum(t==16))>400 and all(not s.walkable(x+.5,y+.5) for y,x in zip(*np.where(t==16))),'interior cliff faces have server collision')
check(all(t[q['y'],q['x']]==1 for q in s.WORLD['places'][54:58]),'four landing access roads meet their ferry terminals')
deck=b['crossing']
check(s.walkable(deck['x'],deck['y']) and not s.walkable(deck['x'],deck['y']+1) and not s.walkable(deck['x'],deck['y']-1),'bridge deck accepts its center and rejects departure through either rail')
base=np.asarray(Image.open(root/'assets/sprites/footbridge.png'))
front=np.asarray(Image.open(root/'assets/sprites/footbridge-front.png'))
visible=front[:,:,3]>0
check(np.array_equal(front[visible],base[visible]) and 0<visible.sum()<(base[:,:,3]>0).sum(),'foreground rail retains exact painted RGBA pixels and shares its underlay anchor')
check(not s.walkable(b['x']-4.2,b['y']-1.8) and s.walkable(water_x+.5,bank_y-6+.5) and s.water(water_x+.5,bank_y-6+.5),'inn footprint blocks movement and the open channel allows wading')
# The API tests below use an isolated real SQLite file and actual HTTP cookies.
with tempfile.TemporaryDirectory() as tmp:
    db=Path(tmp)/'qa.sqlite3'
    legacy=sqlite3.connect(db)
    legacy.execute('CREATE TABLE accounts (id INTEGER PRIMARY KEY, username TEXT NOT NULL COLLATE NOCASE UNIQUE,salt BLOB NOT NULL,password_hash BLOB NOT NULL,realm INTEGER NOT NULL,x REAL NOT NULL,y REAL NOT NULL,session_hash BLOB,expires REAL NOT NULL DEFAULT 0)')
    salt=b'migration-fixture';old_hash=s.hashpw('existing-test-password',salt)
    legacy.execute('INSERT INTO accounts(id,username,salt,password_hash,realm,x,y) VALUES(?,?,?,?,?,?,?)',(17,'LegacyReader',salt,old_hash,0,b['x']-4.2,b['y']-1.8));legacy.commit();legacy.close()
    s.init(str(db));s.INSPECTORS.clear()
    h=ThreadingHTTPServer(('127.0.0.1',0),s.Handler);Thread(target=h.serve_forever,daemon=True).start();url='http://127.0.0.1:'+str(h.server_port)
    def client():return build_opener(HTTPCookieProcessor(CookieJar()))
    def call(b,path,data=None):
        req=Request(url+path,data=json.dumps(data).encode() if data is not None else None,headers={'Content-Type':'application/json'})
        try:
            with b.open(req,timeout=8) as r:return r.status,json.load(r)
        except HTTPError as e:return e.code,json.loads(e.read())
    legacy_user=client()
    lc,ls=call(legacy_user,'/api/login',dict(username='legacyreader',password='existing-test-password'))
    check(lc==200 and ls['me']['name']=='LegacyReader' and s.walkable(ls['me']['x'],ls['me']['y']),'an original-schema account signs in and resolves a newly obstructed saved location')
    check(s.DB.execute('SELECT id,password_hash FROM accounts WHERE username=?',('LegacyReader',)).fetchone()==(17,old_hash),'migration retains the original account ID and password hash')
    a,other=client(),client();password='qa-local-long-password'
    code,v=call(a,'/api/register',dict(username='AlderReader',password=password,realm=0,village=True));assert code==200
    check(v['stop']==1 and not v['inspector'],'ordinary registration arrives at the village without inspection permission')
    check(call(a,'/api/teleport',dict(x=470,y=430,inspector=True))[0]==403,'client-supplied privilege field cannot grant inspection')
    check(call(other,'/api/travel',dict(destination=0))[0]==401,'signed-out boarding rejected')
    check(call(a,'/api/travel',dict(destination=57))[0]==403,'unlisted distant route rejected')
    check(call(a,'/api/travel',dict(destination=True))[0]==400,'invalid destination type rejected')
    s.INSPECTORS.add('alderreader')
    def walk_to(dx,dy,done):
        deadline=time.monotonic()+3
        while time.monotonic()<deadline:
            time.sleep(.08);code,reply=call(a,'/api/tick',dict(dx=dx,dy=dy));assert code==200
            if done(reply['me']):return True
        return False
    deck=b['crossing'];yy=deck['y'];west=deck['channelLeft']-1;east=deck['channelRight']+1
    assert call(a,'/api/teleport',dict(x=west,y=yy))[0]==200
    check(walk_to(1,0,lambda person:person['x']>=east+.25) and walk_to(-1,0,lambda person:person['x']<=west+.72),'real timed HTTP movement crosses the entire footbridge eastbound and westbound')
    assert call(a,'/api/teleport',dict(x=b['x'],y=b['y']))[0]==200
    result=call(a,'/api/travel',{'destination':0});assert result[0]==200
    check(call(a,'/api/travel',{'destination':0})[0]==409,'repeat boarding leaves a single pending journey')
    check(call(a,'/api/teleport',{'x':470,'y':430})[0]==409,'inspection cannot interrupt a pending passage')
    before=call(a,'/api/session',{})[1]['me']
    assert call(a,'/api/tick',dict(dx=1,dy=0))[1]['me']['x']==before['x']
    expiry=result[1]['journey']['arrival']
    with s.LOCK:s.DB.close();s.init(str(db))
    check(call(a,'/api/session',{})[1]['journey']['arrival']==expiry,'a pending coach ticket and session survive database reopening')
    time.sleep(max(0,expiry-time.time())+.06)
    result=call(a,'/api/session',{})[1]
    check(result['journey'] is None and result['stop']==0,'the coach arrives at the correct capital on its actual deadline')
    call(a,'/api/teleport',{'x':s.WORLD['places'][54]['x'],'y':s.WORLD['places'][54]['y']})
    result=call(a,'/api/travel',{'destination':55})[1]
    time.sleep(max(0,result['journey']['arrival']-time.time())+.06)
    end=call(a,'/api/session',{})[1]
    check(end['stop']==55,'actual timed ferry arrives at the opposite lake shore')
    check(any(r['kind']=='return passage' and r['id']==1 for r in end['routes']),'a visited village unlocks return passage from another terminal')
    check(not any(r['kind']=='return passage' and r['id']==40 for r in end['routes']),'unvisited stops remain unavailable for return passage')
    r=call(a,'/api/teleport',{'x':b['x']+7,'y':b['y']+4})[1]
    check(not r['routes'] and call(a,'/api/travel',{'destination':1})[0]==403,'boarding outside a station catchment is rejected')
    check(call(a,'/api/tick',{'dx':'far','dy':0})[0]==400,'nonnumeric movement rejected')
    check(call(a,'/api/chunk?x=-1&y=0')[0]==400,'negative chunk request rejected')
    r=call(a,'/api/chunk?x=4&y=4')[1]
    check(len(base64.b64decode(r['t']))==4096 and len(base64.b64decode(r['p']))==4096 and len(r['objects'])>30,'streamed benchmark chunk includes two 4096-byte layers and a spatial object list')
    # A concurrent read-only request batch checks consistent bytes for the same static resource.
    with concurrent.futures.ThreadPoolExecutor(max_workers=6) as pool:responses=list(pool.map(lambda _:call(client(),'/api/chunk?x=4&y=4')[1]['t'],range(12)))
    check(len(set(responses))==1,'12 requested chunk reads return identical terrain bytes')
    for i in range(155):s.chunk(i%48,i//48)
    check(s.chunk.cache_info().currsize==128,'terrain reply cache stays bounded after 155 distinct chunk reads')
    h.shutdown();h.server_close();s.DB.close()
print('METRICS',json.dumps(dict(geographicTiles=s.W*s.H,traversableTerrain=int(s.WORLD['walkable']),connectedAfterStaticAndBenchmarkFootprints=int((components==main).sum()),legacyPartialEightByEightPlots=parcels,bridgeTiles=int((t==5).sum()),transportLinks=len(roads))))
