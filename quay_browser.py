"""Capture ordinary-player arrival and walking access to Greyhaven's dock."""
import asyncio,base64,io,json,sys,urllib.request
from PIL import Image
from pathlib import Path
import websockets
import browser_test as h
out=Path('evidence/quay')
async def run(target,base):
 url=json.load(urllib.request.urlopen(target+'/json/list'))[0]['webSocketDebuggerUrl']
 async with websockets.connect(url,max_size=32000000,ping_interval=None) as ws:
  b=h.Browser(ws);await b.call('Runtime.enable');await b.viewport(1280,800)
  await b.call('Page.navigate',{'url':base})
  await b.until("typeof ready!=='undefined'&&ready&&!$('login').hidden")
  await b.js("post('register',{username:'Quayside',password:'walking-audit-run',realm:2}).then(enter)")
  await b.until("joined&&$('streamStatus').hidden&&!state.inspector")
  async def shot(name):
   data=await b.call('Page.captureScreenshot',{'format':'jpeg','quality':92})
   (out/(name+'.jpg')).write_bytes(base64.b64decode(data['data']))
  if '--baseline' not in sys.argv:
   raw=await b.js("cv.toDataURL('image/png').split(',')[1]")
   (out/'arrival-canvas.png').write_bytes(base64.b64decode(raw))
  await shot('baseline' if '--baseline' in sys.argv else 'arrival')
  if '--baseline' in sys.argv:return
  for name,x,y in [('chandlers-court',2573.5,461.5),('slipways',2598.5,441.5),('market-return',2560.5,485.5)]:
   await b.js(f"post('navigate',{{x:{x},y:{y}}})")
   await b.until(f"Math.hypot(state.me.x-{x},state.me.y-{y})<.6",seconds=40)
   await asyncio.sleep(.3);await shot(name)
   print('PASS ordinary shipwright road',name,flush=True)
  for name,x,y in [('landing',2569.5,485.5),('berth',2569.5,481.5),('warehouse',2561.5,491.5),('return',2560.5,485.5)]:
   await b.js(f"post('navigate',{{x:{x},y:{y}}})")
   await b.until(f"Math.hypot(state.me.x-{x},state.me.y-{y})<.6")
   await asyncio.sleep(.25);await shot(name)
   print('PASS ordinary walking route',name,x,y,flush=True)
  for stop,name,x,y in [(58,'west-cove',2621.5,419.5),(59,'needle-light',2680.5,359.5)]:
   if stop==58:
    await b.js("post('navigate',{x:2569.5,y:481.5})")
    await b.until("state.stop===10&&Math.hypot(state.me.x-2569.5,state.me.y-481.5)<.6")
   await b.click('travelOpen')
   await b.until("!$('passChart').hidden")
   if stop==58:await shot('departure-board')
   await b.js(f"document.querySelector('#routes [data-stop=\"{stop}\"]').click()")
   await b.until("state.me.aboard&&state.journey")
   if stop==58:
    deadline=await b.js("state.journey.arrival")
    await b.call('Page.reload')
    await b.until("typeof joined!=='undefined'&&joined&&state?.me.aboard")
    assert await b.js("state.journey.arrival")==deadline
    print('PASS reopened ordinary session aboard with unchanged arrival deadline',flush=True)
    frames=[]
    for i in range(15):
     data=await b.call('Page.captureScreenshot',{'format':'jpeg','quality':88})
     frames.append(Image.open(io.BytesIO(base64.b64decode(data['data']))).resize((768,480)))
     await asyncio.sleep(.12)
    frames[0].save(out/'ferry.webp',save_all=True,append_images=frames[1:],duration=185,loop=0)
   await shot('sailing-'+name)
   assert await b.js("state.me.aboard&&Scene.stats().objects>0")
   await b.until(f"state.stop==={stop}&&!state.journey",seconds=50)
   await b.js(f"post('navigate',{{x:{x},y:{y}}})")
   await b.until(f"Math.hypot(state.me.x-{x},state.me.y-{y})<.6",seconds=35)
   await asyncio.sleep(.4);await shot(name)
   print('PASS ferry and walking route to',name,flush=True)
   if stop==58:
    await b.js("post('navigate',{x:2645.5,y:430.5})")
    await b.until("state.stop===58",seconds=35)
  assert not b.errors,b.errors
if __name__=='__main__':h.run=run;asyncio.run(h.main())
