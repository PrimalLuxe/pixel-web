"""Visit actual game destinations with an explicitly authorized disposable inspection account."""
import asyncio,base64,json,math,urllib.request,os
from pathlib import Path
import websockets
import browser_test as harness
from browser_test import Browser,server
OUT=Path(__file__).parent/'evidence'/'continent'
async def capture(target,base):
    OUT.mkdir(parents=True,exist_ok=True)
    url=json.load(urllib.request.urlopen(target+'/json/list'))[0]['webSocketDebuggerUrl']
    async with websockets.connect(url,ping_interval=None,max_size=32*1024**2) as ws:
        b=Browser(ws);await b.call('Runtime.enable');await b.call('Page.enable');await b.viewport(1280,800);await b.call('Page.navigate',{'url':base})
        await b.until("typeof ready!=='undefined'&&ready")
        await b.js("post('register',{username:'Wayfarer',password:'expedition-test-password',realm:0,village:true}).then(enter)")
        server.INSPECTORS.add('wayfarer');await b.until('state.inspector')
        await b.js("window.paintKeys=new Set();window.paint=Vault.draw;Vault.draw=function(c,k,...args){window.paintKeys.add(k);return window.paint(c,k,...args)}")
        world=server.WORLD;places=world['places']
        shots=[]
        for r in range(9):
            for j in [0,4,1,2]:
                p=places[r*5+j]; shots.append((p['name'],p['x'],p['y'],p['kind']))
        for seat in world['royalSeats']:
            shots.append((seat['name'],seat['x'],seat['y'],'royal seat'))
        for p in places[45:]:shots.append((p['name'],p['x'],p['y'],p['kind']))
        for lm in world['landmarks']:
            if lm['name'] in ('The Slipways','Kittiwake Strand','March Deep','Copper Adit','Hammer Quarry','Redmoor Smelting Yard'):shots.append((lm['name'],lm['x'],lm['y'],'working district'))
        q=world['galleries'][0];shots.append((q['name'],*q['exit'],'underground'))
        for i,bridge in enumerate(world['bridges']):
            shots.append((f'Crossing {i+1:02} '+bridge['asset'],bridge['x'],bridge['y'],'bridge'))
        def nearest(x,y,codes,far=140):
            pts=[(x+dx,y+dy) for dy in range(-far,far+1,2) for dx in range(-far,far+1,2) if server.T[(y+dy)*server.W+x+dx] in codes]
            for a,k in sorted(pts,key=lambda q:(q[0]-x)**2+(q[1]-y)**2):
                if server.walkable(a+.5,k+.5):return a,k
            raise ValueError((x,y,codes))
        for name,x,y,codes in [('Whitehart pines',2360,400,[12]),('The west coppice',480,1140,[12]),('Aster floodplain',650,777,[10]),('Greyback pass',2240,320,[13]),('Heron Mere',2600,1800,[10]),('Chalk valley',2750,1240,[13]),('Royal road',660,790,[1]),('Orchard farmland',340,270,[7,20]),('Hearthwick grain yards',1545,1185,[7,21]),('Westmere shore',700,1450,[10])]:
            a,k=nearest(x,y,codes);shots.append((name,a,k,'landscape'))
        for site in world.get('wildSites',[]):shots.append((site['name'],site['x'],site['y'],'wilderness site'))
        x,y,_=world['reservePlots'][len(world['reservePlots'])//2];shots.append(('Open frontier',x+25,y+25,'reserve'))
        record=[];samples=[]
        async def jpg(name):
            r=await b.call('Page.captureScreenshot',{'format':'jpeg','quality':83});(OUT/(name+'.jpg')).write_bytes(base64.b64decode(r['data']))
        for i,(name,x,y,kind) in enumerate(shots):
            x,y=server.landing(math.floor(x)+.5,math.floor(y)+.5)
            await b.js(f"(async()=>{{operation=true;try{{const p=await post('teleport',{{x:{x},y:{y}}});await preload(p.me.x,p.me.y);accept(p,true);}}finally{{operation=false}}}})()")
            await b.until(f"Math.abs(camera.x-{x})<1&&Scene.stats().characters.some(c=>c.local&&Math.abs(c.x-{x})<1)&&document.getElementById('streamStatus').hidden")
            await asyncio.sleep(.075)
            st=await b.js('Scene.stats()');assert st['objects']>0 and len(st['characters'])>0
            slug=f'{i+1:02}-'+''.join(c if c.isalnum() else '-' for c in name).lower()
            await jpg(slug)
            record.append(dict(file=slug+'.jpg',name=name,x=x,y=y,kind=kind,drawnObjects=st['objects'],characters=st['characters']))
            if name in ['Alderreach','Hearthwick','Whitehart pines','Hearthwick grain yards','Open frontier','Greyback pass']:
                frame=await b.js("""new Promise(resolve=>{const intervals=[],cpu=[];let old=0;function tick(t){if(old)intervals.push(t-old);old=t;cpu.push(Scene.stats().drawMs);if(intervals.length>=45){intervals.sort((a,b)=>a-b);cpu.sort((a,b)=>a-b);resolve({frames:intervals.length,frameMedianMs:intervals[22],frameP95Ms:intervals[42],drawMedianMs:cpu[23],drawP95Ms:cpu[43],chunks:chunks.size,patches:Scene.cacheSize(),objects:Scene.stats().objects});}else requestAnimationFrame(tick);}requestAnimationFrame(tick);})""")
                samples.append(dict(scene=name,**frame))
            if i%10==0:print('CAPTURED',i+1,name,flush=True)
        await b.click('miniOpen');await b.until('mapOpen');await asyncio.sleep(.15);await jpg('continental-atlas')
        await b.click('atlasRoutes');assert await b.js('showRoutes');await jpg('passage-atlas');await b.click('atlasClose')
        (OUT/'drawn-assets.json').write_text(json.dumps(await b.js('Array.from(window.paintKeys).sort()'),indent=2))
        assert not b.errors,b.errors
        (OUT/'captures.json').write_text(json.dumps(record,indent=2));(OUT/'performance.json').write_text(json.dumps(samples,indent=2));print('PASS',len(record),'scenes, six timing samples, atlas; no uncaught browser errors',flush=True)
if __name__=='__main__':
    harness.run=capture;asyncio.run(harness.main())
