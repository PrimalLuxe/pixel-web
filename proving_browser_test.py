"""Live movement and presentation comparison in the real registered world."""
import asyncio,base64,io,json,urllib.request
from pathlib import Path
from PIL import Image
from threading import Event
import websockets
import browser_test as h
OUT=Path(__file__).resolve().parent/'evidence'/'proving'
allow_vault=Event()
class LoadingProbe(h.FaultOnce):
 def do_GET(self):
  if self.path=='/assets/vault.png':allow_vault.wait(8)
  return super().do_GET()
async def run(target,base):
 OUT.mkdir(parents=True,exist_ok=True)
 url=json.load(urllib.request.urlopen(target+'/json/list'))[0]['webSocketDebuggerUrl']
 async with websockets.connect(url,max_size=32*1024**2) as ws:
  b=h.Browser(ws);await b.call('Runtime.enable');await b.call('Page.enable');await b.viewport(1280,800)
  await b.call('Page.navigate',{'url':base})
  await b.until("document.querySelector('.loadtrack')?.getAttribute('aria-valuenow')==='17'")
  loading=await b.call('Page.captureScreenshot',{'format':'jpeg','quality':90})
  (OUT/'harbor-loading.jpg').write_bytes(base64.b64decode(loading['data']))
  allow_vault.set();await b.until("typeof ready!=='undefined'&&ready")
  await b.js("post('register',{username:'Sailor',password:'greyhaven-inspection',realm:2}).then(enter)")
  await b.until("state && Scene.stats().characters.some(c=>c.local) && $('streamStatus').hidden")
  async def shot(name):
   d=await b.call('Page.captureScreenshot',{'format':'jpeg','quality':88});f=base64.b64decode(d['data']);(OUT/(name+'.jpg')).write_bytes(f);return f
  await shot('capital-arrival');frames=[];facings={}
  for key,face in [('d','E'),('s','S'),('a','W'),('w','N')]:
   await b.js("window.dispatchEvent(new KeyboardEvent('keydown',{key:"+json.dumps(key)+"}))")
   await b.until("Scene.stats().characters.some(c=>c.local&&c.key.startsWith('unarmed_walk-"+face+"'))")
   for i in range(4):
    d=await b.call('Page.captureScreenshot',{'format':'jpeg','quality':82});frames.append(Image.open(io.BytesIO(base64.b64decode(d['data']))).resize((800,500)))
   await b.js("window.dispatchEvent(new KeyboardEvent('keyup',{key:"+json.dumps(key)+"}))")
   facings[face]=await b.js('state.me.dir')
  frames[0].save(OUT/'four-facing-walk.webp',save_all=True,append_images=frames[1:],duration=180,loop=0,quality=79)
  await b.until("Scene.stats().characters.some(c=>c.local&&c.key.startsWith('unarmed_idle-'))")
  await b.click('miniOpen');await b.js("selectDest(560,1870,'Ironmarch')");await b.click('waySet');await b.until("!$('wayInfo').hidden && $('wayInfo').textContent.includes('tiles')")
  print('PASS four full-body walk directions, idle, waypoint and live NPC rendering',facings,await b.js('Scene.stats().characters.filter(c=>c.human).length'),flush=True)
  h.server.INSPECTORS.add('sailor');await b.until('state.inspector')
  async def at(x,y):
   await b.js(f"(async()=>{{operation=true;try{{const s=await post('teleport',{{x:{x},y:{y}}});await preload(s.me.x,s.me.y);accept(s,true)}}finally{{operation=false}}}})()")
   await b.until(f"Math.abs(camera.x-{x})<1&&$('streamStatus').hidden")
  await at(298,273)
  async def click_ground(x,y):
   pt=await b.js(f"(()=>{{const r=cv.getBoundingClientRect();return {{x:r.left+r.width*(.5+({x}-camera.x)*24/cv.width),y:r.top+r.height*(.5+({y}-camera.y)*24/cv.height)}}}})()")
   for event in ['mousePressed','mouseReleased']:await b.call('Input.dispatchMouseEvent',dict(type=event,**pt,button='left',clickCount=1))
  await click_ground(302.5,273.3);await b.until("state.me.moving&&state.me.dir==='right'")
  travel=[];last=await b.js('state.me.x');trail=[]
  for i in range(24):
   raw=await b.call('Page.captureScreenshot',{'format':'jpeg','quality':84});travel.append(Image.open(io.BytesIO(base64.b64decode(raw['data']))).resize((800,500)))
   x=await b.js('state.me.x');assert abs(x-last)<2.2,(x,last);last=x;trail.append(x);await asyncio.sleep(.12)
   if x>=306:break
  assert last>=306,trail
  travel[0].save(OUT/'click-bridge-crossing.webp',save_all=True,append_images=travel[1:],duration=180,loop=0,quality=80)
  q=h.server.WORLD['galleries'][0];await at(*q['entrance']);await b.until("!$('gallery').hidden")
  await b.click('gallery');await b.until("$('gallery').textContent==='Leave the gallery'&&$('streamStatus').hidden");await shot('march-deep')
  await b.click('gallery');await b.until("$('gallery').textContent==='Enter March Deep'")
  print('PASS actual canvas click traversed bridge to opposite bank; entered and exited gallery through both doors',flush=True)
  assert not b.errors,b.errors
if __name__=='__main__':h.FaultOnce=LoadingProbe;h.run=run;asyncio.run(h.main())
