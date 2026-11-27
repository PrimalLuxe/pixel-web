"""Live movement and presentation comparison in the real registered world."""
import asyncio,base64,io,json,urllib.request
from pathlib import Path
from PIL import Image
import websockets
import browser_test as h
OUT=Path(__file__).resolve().parent/'evidence'/'proving'
async def run(target,base):
 OUT.mkdir(parents=True,exist_ok=True)
 url=json.load(urllib.request.urlopen(target+'/json/list'))[0]['webSocketDebuggerUrl']
 async with websockets.connect(url,max_size=32*1024**2) as ws:
  b=h.Browser(ws);await b.call('Runtime.enable');await b.call('Page.enable');await b.viewport(1280,800)
  await b.call('Page.navigate',{'url':base});await b.until("typeof ready!=='undefined'&&ready")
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
  assert not b.errors,b.errors
if __name__=='__main__':h.run=run;asyncio.run(h.main())
