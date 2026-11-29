"""Atlas world inspection server. Python 3.10+, standard library only. Local test mode."""
import scenery, transit, landscape_state, navigation
from functools import lru_cache
import argparse, base64, hashlib, hmac, json, math, mimetypes, re, secrets, sqlite3, threading, time, zlib
from pathlib import Path
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from http.cookies import SimpleCookie
from urllib.parse import urlsplit,parse_qs
ROOT=Path(__file__).resolve().parent
WORLD=json.loads((ROOT/'world.json').read_text()); W,H= WORLD['width'],WORLD['height']; CH=64
T=zlib.decompress((ROOT/'terrain.bin').read_bytes()); P=zlib.decompress((ROOT/'provinces.bin').read_bytes()); assert len(T)==len(P)==W*H
CATALOG=scenery.Catalog(WORLD,T,P)
from tools.patrols import ident
PATROLS=json.loads((ROOT/'patrols.json').read_text())
for objects in CATALOG.static.values():
 for obj in objects:
  path=PATROLS.get(ident(obj))
  if path:obj.update(human=True,patrol=path)
INSPECTORS=set()
PUBLIC_WORLD={**{k:v for k,v in WORLD.items() if k not in ('reservePlots','watersheds','wildSites')},'places':[{k:v for k,v in place.items() if k not in ('props','actors','buildings')} for place in WORLD['places']]}
REG=json.loads((ROOT/'asset_registry.json').read_text())
LOCK=threading.RLock(); DB=None; ACTIVE={}; LIMIT={}; SESSION_TTL=7*86400; ITER=600_000
class APIError(Exception):
 def __init__(self,message,status=400):super().__init__(message);self.status=status
def verify_installation():
 from integrity import verify
 verify(ROOT)
def init(path):
 global DB
 DB=sqlite3.connect(path,check_same_thread=False); DB.execute('PRAGMA journal_mode=WAL');DB.execute('CREATE TABLE IF NOT EXISTS accounts (id INTEGER PRIMARY KEY, username TEXT NOT NULL COLLATE NOCASE UNIQUE, salt BLOB NOT NULL, password_hash BLOB NOT NULL, realm INTEGER NOT NULL,x REAL NOT NULL,y REAL NOT NULL,session_hash BLOB, expires REAL NOT NULL DEFAULT 0)');DB.execute('CREATE UNIQUE INDEX IF NOT EXISTS session_lookup ON accounts(session_hash)');DB.commit();ACTIVE.clear();LIMIT.clear();transit.setup(DB);landscape_state.setup(DB,CATALOG);chunk.cache_clear()
def hashpw(p,s):return hashlib.pbkdf2_hmac('sha256',p.encode(),s,ITER)
def digest(token):return hashlib.sha256(token.encode()).digest()
def valid_creds(name,pw):
 if not isinstance(name,str) or not re.fullmatch(r'[A-Za-z0-9][A-Za-z0-9_-]{2,23}',name):raise APIError('Username: 3–24 letters, digits, underscores or hyphens.')
 if not isinstance(pw,str) or not 10<=len(pw)<=128 or len(pw.encode())>512:raise APIError('Password must contain 10–128 characters.')
def issue(uid):
 if uid in ACTIVE:save(ACTIVE[uid])
 token=secrets.token_urlsafe(32);DB.execute('UPDATE accounts SET session_hash=?, expires=? WHERE id=?',(digest(token),time.time()+SESSION_TTL,uid));DB.commit();ACTIVE.pop(uid,None);return token
def auth(d,register):
 name=d.get('username');pw=d.get('password');valid_creds(name,pw)
 if register:
  realm=d.get('realm');
  if type(realm) is not int or not 0<=realm<9:raise APIError('Choose a kingdom.')
  salt=secrets.token_bytes(16);hp=hashpw(pw,salt);r=WORLD['realms'][realm]
  if realm==0 and d.get('village') is True:r=WORLD['places'][WORLD['benchmark']]
  with LOCK:
   try:cur=DB.execute('INSERT INTO accounts(username,salt,password_hash,realm,x,y) VALUES(?,?,?,?,?,?)',(name,salt,hp,realm,r['x']+.5,r['y']+.5));uid=cur.lastrowid;DB.commit()
   except sqlite3.IntegrityError:raise APIError('That username is already registered.',409)
   return issue(uid)
 with LOCK:row=DB.execute('SELECT id,salt,password_hash FROM accounts WHERE username=?',(name,)).fetchone()
 hp=hashpw(pw,row[1] if row else b'\0'*16)
 if not row or not hmac.compare_digest(hp,row[2]):raise APIError('Incorrect username or password.',401)
 with LOCK:return issue(row[0])
def player(token):
 if not isinstance(token,str) or len(token)>100:raise APIError('Sign in to continue.',401)
 row=DB.execute('SELECT id,username,realm,x,y FROM accounts WHERE session_hash=? AND expires>?',(digest(token),time.time())).fetchone()
 if not row:raise APIError('Session expired or replaced by another login.',401)
 uid,name,realm,x,y=row;p=ACTIVE.get(uid)
 if p is None:
  try:x,y=landing(x,y)
  except APIError:
   # A previous save can be in the new sound, beyond the ordinary landing search.
   if not (2702<=x<2850 and 365<=y<547 and T[int(y)*W+int(x)]==22):raise
   quay=WORLD['places'][10];x,y=landing(quay['x']+.5,quay['y']+.5)
   with DB:DB.execute('UPDATE accounts SET x=?,y=? WHERE id=?',(x,y,uid))
  p=dict(id=uid,name=name,realm=realm,x=x,y=y,appearance=landscape_state.appearance(DB,uid),dir='down',moving=False,running=False,last=time.monotonic(),saved=0);ACTIVE[uid]=p
 return p
def walkable(x,y):
 if not (0.3<=x<W-.3 and .3<=y<H-.3):return False
 return all(T[int(yy)*W+int(xx)] not in (8,9,16,22,27) and not CATALOG.blocked(xx,yy) for xx,yy in [(x-.22,y-.22),(x+.22,y-.22),(x-.22,y+.22),(x+.22,y+.22)])
def landing(x,y):
 if walkable(x,y):return x,y
 for radius in range(1,30):
  for dx in range(-radius,radius+1):
   for dy in (-radius,radius):
    if walkable(x+dx,y+dy):return x+dx,y+dy
  for dy in range(1-radius,radius):
   for dx in (-radius,radius):
    if walkable(x+dx,y+dy):return x+dx,y+dy
 raise APIError('No safe arrival near this stop.',409)
def save(p):DB.execute('UPDATE accounts SET x=?,y=? WHERE id=?',(p['x'],p['y'],p['id']));DB.commit();p['saved']=time.monotonic()
def water(x,y):return T[int(y)*W+int(x)] in (4,23)
def navigate(p,d):
 if transit.journey(DB,p):raise APIError('Finish your journey first.',409)
 x,y=d.get('x'),d.get('y')
 if not all(type(v) in (int,float) and math.isfinite(v) for v in (x,y)) or math.hypot(x-p['x'],y-p['y'])>85:raise APIError('Choose a nearby destination.')
 start=p['x'],p['y'];cost=lambda a,b:1/navigation.WATER_SPEED if water(a,b) else 1
 decks=[WORLD['places'][WORLD['benchmark']]['crossing'],*WORLD['bridges']]
 deck=next((q for q in decks if abs(x-q['x'])<=q['width']*.51 and q['y']-q['width']*.42<=y<=q['y']+1.1),None)
 path=navigation.bridge_route(start,deck,walkable,cost) if deck else navigation.route(start,(x,y),walkable,cost)
 if not path:raise APIError('No clear walking route to that point.',409)
 p['path']=path
def slide(x,y,dx,dy):
 if not (dx or dy):return x,y
 if walkable(x+dx,y+dy):return x+dx,y+dy
 # Resolve the last fraction of this collision substep at a stable ground contact.
 low,high=0.,1.
 for _ in range(10):
  fraction=(low+high)/2
  if walkable(x+fraction*dx,y+fraction*dy):low=fraction
  else:high=fraction
 return x+low*dx,y+low*dy
def move(p,dx,dy,run=False,paused=False):
 if not all(type(v) in (int,float) and math.isfinite(v) for v in (dx,dy)):raise APIError('Invalid movement.')
 now=time.monotonic();dt=min(.25,max(0,now-p['last']));p['last']=now
 if dx or dy or paused:p.pop('path',None)
 old=p['x'],p['y'];manual=math.hypot(dx,dy);p['running']=run is True and p.get('appearance')!='cloak'
 speed=navigation.RUN_SPEED if p['running'] else navigation.WALK_SPEED
 while dt>1e-6:
  path=p.get('path');step=min(dt,.035)
  if manual:ux,uy=dx/manual,dy/manual;distance=float('inf')
  elif path:
   tx,ty=path[0];vx,vy=tx-p['x'],ty-p['y'];distance=math.hypot(vx,vy)
   if distance<1e-6:path.pop(0);continue
   ux,uy=vx/distance,vy/distance
  else:break
  pace=speed*(navigation.WATER_SPEED if water(p['x'],p['y']) else 1)
  length=min(distance,step*pace);dt-=length/pace
  p['dir']=('right' if ux>0 else 'left') if abs(ux)>abs(uy) else ('down' if uy>0 else 'up')
  bx,by=p['x'],p['y']
  if walkable(bx+ux*length,by+uy*length):p['x']+=ux*length;p['y']+=uy*length
  elif manual:
   x,y=slide(bx,by,ux*length,0);p['x'],p['y']=slide(x,y,0,uy*length)
  else:p.pop('path',None);break
 p['moving']=math.dist(old,(p['x'],p['y']))>.00001
 if now-p['saved']>4:save(p)
def teleport(p,x,y):
 if p['name'].casefold() not in INSPECTORS:raise APIError('Inspection permission required.',403)
 if transit.journey(DB,p):raise APIError('Finish your journey first.',409)
 if not all(type(v) in (float,int) and math.isfinite(v) for v in (x,y)):raise APIError('Invalid destination.')
 if not (0<=x<W and 0<=y<H):raise APIError('Destination outside the world.')
 x=int(x)+.5;y=int(y)+.5
 if not walkable(x,y):raise APIError('Choose land, not water or mountain peaks.')
 p.pop('path',None);p.update(x=x,y=y,moving=False,last=time.monotonic());save(p)
def gallery(p):
 for q in WORLD.get('galleries',[]):
  for near,far in [('entrance','exit'),('exit','entrance')]:
   if math.dist((p['x'],p['y']),q[near])<2.2:return q[far],('Enter March Deep' if near=='entrance' else 'Leave the gallery')
 return None
def snapshot(p):
 trip=transit.arrive(DB,p,WORLD,landing);transit.visit(DB,p,WORLD)
 now=time.monotonic();wall=time.time()
 p['sailing']=transit.sailing(trip,WORLD,wall)
 def public(q):
  body={k:q[k] for k in ('name','realm','x','y','dir','moving','running','appearance')}
  if q.get('sailing'):body.update(**q['sailing'],aboard=True,moving=False,running=False)
  return body
 me=public(p);i=int(me['y'])*W+int(me['x'])
 peers=[public(q) for q in ACTIVE.values() if q is not p and now-q['last']<15]
 peers=[q for q in peers if abs(q['x']-me['x'])<85 and abs(q['y']-me['y'])<85];portal=gallery(p);return dict(gallery=portal[1] if portal else None,revision=len(CATALOG.removed),timber=landscape_state.nearby(CATALOG,p) if not trip else None,serverTime=time.time(),inspector=p['name'].casefold() in INSPECTORS,stop=None if trip else p.get('at_stop'),routes=[] if trip else transit.choices(DB,p,WORLD),journey=trip,me=me,players=peers,online=sum(now-q['last']<15 for q in ACTIVE.values()),province=P[i],terrain=T[i])
@lru_cache(maxsize=128)
def chunk(cx,cy):
 if not (0<=cx<W//CH and 0<=cy<H//CH):raise APIError('Chunk outside world.',404)
 def get(a):return base64.b64encode(b''.join(a[y*W+cx*CH:y*W+cx*CH+CH] for y in range(cy*CH,(cy+1)*CH))).decode()
 return dict(revision=len(CATALOG.removed),x=cx,y=cy,t=get(T),p=get(P),objects=CATALOG.objects(cx,cy))
STATIC={'/':'index.html','/index.html':'index.html','/style.css':'style.css','/game.js':'game.js','/art.js':'art.js','/atlas.png':'atlas.png'}
STATIC.update({'/asset_registry.json':'asset_registry.json','/assets/vault.png':'assets/vault.png','/borders.png':'borders.png','/render.js':'render.js','/interface.css':'interface.css'})
STATIC.update({'/assets/sprites/'+k+'.png':'assets/sprites/'+k+'.png' for k,e in REG['assets'].items() if e['renderer_use']!='review only'})
PROVING=json.loads((ROOT/'assets/proving/registry.json').read_text())
for resource in ['assets/arrival/admiralty.png','assets/proving/registry.json',*(p['path'] for p in PROVING['pages'].values())]:STATIC['/'+resource]=resource
class Handler(BaseHTTPRequestHandler):
 def log_message(self,*args):pass
 def reply(self,data,status=200,cookie=None):
  b=json.dumps(data,separators=(',',':'),allow_nan=False).encode();self.send_response(status);self.send_header('Content-Type','application/json');self.send_header('Content-Length',str(len(b)));self.send_header('Cache-Control','no-store');self.send_header('X-Content-Type-Options','nosniff');
  if cookie is not None:self.send_header('Set-Cookie','atlas_session='+cookie+'; Path=/; HttpOnly; SameSite=Strict; '+('Max-Age=604800' if cookie else 'Max-Age=0'))
  self.end_headers();self.wfile.write(b)
 def session(self):
  c=SimpleCookie();c.load(self.headers.get('Cookie',''));return c['atlas_session'].value if 'atlas_session' in c else ''
 def do_GET(self):
  try:
   u=urlsplit(self.path)
   if u.path=='/api/land':
    q=parse_qs(u.query);x=int(q['x'][0]);y=int(q['y'][0]);return self.reply({'passable':walkable(x+.5,y+.5)})
   if u.path=='/api/world':return self.reply(PUBLIC_WORLD)
   if u.path=='/api/chunk':
    q=parse_qs(u.query)
    with LOCK:part=chunk(int(q['x'][0]),int(q['y'][0]))
    return self.reply(part)
   if u.path not in STATIC:return self.send_error(404)
   file=ROOT/STATIC[u.path];b=file.read_bytes();self.send_response(200);self.send_header('Content-Type',mimetypes.guess_type(file)[0] or 'application/octet-stream');self.send_header('Content-Length',str(len(b)));self.send_header('X-Content-Type-Options','nosniff');self.send_header('Cache-Control','no-cache');self.end_headers();self.wfile.write(b)
  except (ValueError,KeyError,APIError):self.reply({'error':'Invalid request.'},400)
  except (BrokenPipeError,ConnectionResetError):pass
 def do_POST(self):
  try:
   origin=self.headers.get('Origin');host=self.headers.get('Host');
   if origin and origin not in ('http://'+str(host),'https://'+str(host)):raise APIError('Cross-origin request blocked.',403)
   if not self.headers.get('Content-Type','').startswith('application/json'):raise APIError('JSON required.',415)
   size=int(self.headers.get('Content-Length','0'))
   if not 0<size<=4096:raise APIError('Invalid request size.')
   d=json.loads(self.rfile.read(size));
   if not isinstance(d,dict):raise APIError('Invalid request.')
   if self.path in ('/api/login','/api/register'):
    key=self.client_address[0];now=time.monotonic()
    with LOCK:
     attempts=[x for x in LIMIT.get(key,[]) if now-x<60]
     if len(attempts)>=12:raise APIError('Too many attempts. Try again in one minute.',429)
     LIMIT[key]=attempts+[now]
    token=auth(d,self.path.endswith('register'))
    with LOCK:return self.reply(snapshot(player(token)),cookie=token)
   with LOCK:
    p=player(self.session())
    if self.path=='/api/logout':save(p);DB.execute('UPDATE accounts SET session_hash=NULL,expires=0 WHERE id=?',(p['id'],));DB.commit();ACTIVE.pop(p['id'],None);return self.reply({'ok':True},cookie='')
    if self.path=='/api/tick':
     if transit.arrive(DB,p,WORLD,landing):p['last']=time.monotonic()
     else:move(p,d.get('dx',0),d.get('dy',0),d.get('run',False),d.get('paused',False))
    elif self.path=='/api/gallery':
     portal=gallery(p)
     if not portal or transit.journey(DB,p):raise APIError('Stand at the mine threshold.',403)
     x,y=landing(*portal[0]);p.update(x=x,y=y,moving=False,last=time.monotonic());p.pop('path',None);save(p)
    elif self.path=='/api/navigate':navigate(p,d)
    elif self.path=='/api/dress':landscape_state.dress(DB,p,d.get('appearance'),APIError)
    elif self.path=='/api/clear-timber':
     if transit.journey(DB,p):raise APIError('Finish your journey first.',409)
     landscape_state.clear(DB,CATALOG,p,d.get('feature'),APIError,chunk.cache_clear)
    elif self.path=='/api/travel':transit.board(DB,p,WORLD,d.get('destination'),APIError);p.pop('path',None)
    elif self.path=='/api/teleport':teleport(p,d.get('x'),d.get('y'))
    elif self.path=='/api/session':p['last']=time.monotonic()
    else:raise APIError('Not found.',404)
    return self.reply(snapshot(p))
  except APIError as e:self.reply({'error':str(e)},e.status)
  except (ValueError,TypeError,OverflowError):self.reply({'error':'Invalid request.'},400)
  except (BrokenPipeError,ConnectionResetError):pass
if __name__=='__main__':
 a=argparse.ArgumentParser();a.add_argument('--port',type=int,default=8765);a.add_argument('--db',default=str(ROOT/'atlas.sqlite3'));a.add_argument('--inspector',action='append',default=[],help='Existing registered account granted inspection on this run');args=a.parse_args();verify_installation();init(args.db);
 for name in args.inspector:
  if not DB.execute('SELECT 1 FROM accounts WHERE username=?',(name,)).fetchone():a.error('Register the inspection account before granting it access.')
  INSPECTORS.add(name.casefold())
 print(f'World inspector: http://127.0.0.1:{args.port}',flush=True);ThreadingHTTPServer(('127.0.0.1',args.port),Handler).serve_forever()
