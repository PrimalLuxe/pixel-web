import server as s, tempfile, time, json, subprocess, sys, urllib.request, http.cookiejar, threading, base64, pathlib
from http.server import ThreadingHTTPServer
s.init(':memory:');server=ThreadingHTTPServer(('127.0.0.1',0),s.Handler);threading.Thread(target=server.serve_forever,daemon=True).start();url='http://127.0.0.1:'+str(server.server_port)
def browser():return urllib.request.build_opener(urllib.request.HTTPCookieProcessor(http.cookiejar.CookieJar()))
def req(b,path,data=None):
 try:
  r=b.open(urllib.request.Request(url+path,data=json.dumps(data).encode() if data is not None else None,headers={'Content-Type':'application/json'} if data is not None else {}),timeout=5);return r.status,json.load(r)
 except urllib.error.HTTPError as e:return e.code,json.load(e)
a,b,c=browser(),browser(),browser();assert req(a,'/api/register',{'username':'Tester','password':'short','realm':0})[0]==400
assert req(a,'/api/register',{'username':'Tester','password':'long-test-password','realm':0})[0]==200
assert req(b,'/api/register',{'username':'tester','password':'long-test-password','realm':0})[0]==409
assert req(b,'/api/login',{'username':'Tester','password':'wrong-password'})[0]==401
assert req(c,'/api/register',{'username':'Other','password':'long-test-password','realm':0})[0]==200
assert any(p['name']=='Other' for p in req(a,'/api/tick',{'dx':0,'dy':0})[1]['players'])
assert req(b,'/api/login',{'username':'Tester','password':'long-test-password'})[0]==200
assert req(a,'/api/tick',{'dx':0,'dy':0})[0]==401
assert req(b,'/api/teleport',{'x':470,'y':430})[0]==403
s.INSPECTORS.add('tester')
for r in s.WORLD['realms']:
 status,p=req(b,'/api/teleport',{'x':r['x'],'y':r['y']});assert status==200,(r,p);assert p['province']//4==r['id']
for p in s.WORLD['places']:assert s.walkable(p['x']+.5,p['y']+.5)
for x,y in [(0,0),(10,1000),(s.W-1,500),(500,s.H-1),(-1,10),(s.W,0)]:assert req(b,'/api/teleport',{'x':x,'y':y})[0]==400
assert all(s.T[i] in (8,9) for i in range(s.W));assert all(s.T[i] in (8,9) for i in range((s.H-1)*s.W,s.H*s.W));assert all(s.T[i*s.W] in (8,9) and s.T[i*s.W+s.W-1] in (8,9) for i in range(s.H))
status,j=req(b,'/api/chunk?x=0&y=0');assert status==200 and len(base64.b64decode(j['t']))==4096
r=s.WORLD['realms'][0];req(b,'/api/teleport',{'x':r['x'],'y':r['y']});time.sleep(.22);j=req(b,'/api/tick',{'dx':1,'dy':0})[1];assert j['me']['x']>r['x']+.5
# Approach a real mountain boundary from the playable side.
wall_x=next(x for x in range(2,s.W//3) if s.T[700*s.W+x-1] in (8,9) and s.walkable(x+.5,700.5))
status,edge=req(b,'/api/teleport',{'x':wall_x,'y':700});assert status==200
for _ in range(5):
 time.sleep(.12);edge=req(b,'/api/tick',{'dx':-1,'dy':0})[1]
assert wall_x+.2<=edge['me']['x']<=wall_x+.5
# Restore known position to verify persistence after logout.
req(b,'/api/teleport',{'x':r['x'],'y':r['y']});time.sleep(.22);j=req(b,'/api/tick',{'dx':1,'dy':0})[1]
assert req(b,'/api/logout',{})[0]==200;assert req(b,'/api/session',{})[0]==401
assert req(b,'/api/login',{'username':'Tester','password':'long-test-password'})[1]['me']['x']==j['me']['x']
assert s.DB.execute('SELECT count(*) FROM accounts').fetchone()[0]==2
print('PASS HTTP: registration, minimum password, case-insensitive uniqueness, wrong password, two players visible, session replacement, all nine capital teleports, all 58 place centers, border and bounds, chunks, movement, logout, saved position')
server.shutdown()
