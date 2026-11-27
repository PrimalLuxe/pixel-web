"""Live synchronized users, repeat actions, collision scenes, art changes and persisted shared timber."""
import asyncio,base64,concurrent.futures,json,math,urllib.request
from pathlib import Path
from urllib.error import HTTPError
from http.cookiejar import CookieJar
import websockets
import browser_test as harness
from browser_test import Browser,server as s
OUT=Path(__file__).parent/'evidence'/'interaction'
async def run(target,base):
    OUT.mkdir(parents=True,exist_ok=True)
    wsurl=json.load(urllib.request.urlopen(target+'/json/list'))[0]['webSocketDebuggerUrl']
    async with websockets.connect(wsurl,ping_interval=None,max_size=32*1024**2) as ws:
        b=Browser(ws);await b.call('Runtime.enable');await b.call('Page.enable');await b.viewport(1280,800);await b.call('Page.navigate',{'url':base});await b.until("typeof ready!=='undefined' && ready")
        await b.js("post('register',{username:'Maren',password:'test-traveler-123',realm:0,village:true}).then(enter)")
        s.INSPECTORS.add('maren');await b.until('joined&&state.inspector')
        other=urllib.request.build_opener(urllib.request.HTTPCookieProcessor(CookieJar()))
        def request(endpoint,data):
            q=urllib.request.Request(base+'api/'+endpoint,data=json.dumps(data).encode(),headers={'Content-Type':'application/json'})
            try:
                with other.open(q) as r:return r.status,json.load(r)
            except HTTPError as e:return e.code,json.load(e)
        assert request('register',dict(username='Rowan',password='test-traveler-234',realm=0,village=True))[0]==200
        assert request('teleport',dict(x=300,y=270))[0]==403
        assert request('dress',dict(appearance='arbitrary-asset'))[0]==400
        s.INSPECTORS.add('rowan')
        async def at(x,y):
            await b.js(f"(async()=>{{operation=true;try{{const s=await post('teleport',{{x:{x},y:{y}}});await preload(s.me.x,s.me.y);accept(s,true)}}finally{{operation=false}}}})()")
            await b.until(f"Scene.stats().characters.some(c=>Math.abs(c.x-({int(x)}+.5))<.2)&&$('streamStatus').hidden")
        async def screen(name):
            r=await b.call('Page.captureScreenshot',{'format':'jpeg','quality':90});(OUT/(name+'.jpg')).write_bytes(base64.b64decode(r['data']))
        assert request('teleport',dict(x=293,y=272))[0]==200
        await b.click('dress');await b.until("state.me.appearance==='cloak'&&Scene.stats().characters.some(c=>c.local && c.key.startsWith('shield_idle-'))")
        await b.until("state.players.some(p=>p.name==='Rowan') && Scene.stats().characters.length>=2")
        await b.js("document.getElementById('toast').hidden=true");await screen('two-travelers')
        await b.key('d');await b.until("Scene.stats().characters.some(c=>c.local && c.key.startsWith('shield_walk-'))");await screen('cloak-in-motion');await b.key('d',False)
        origin_time=await b.js('performance.timeOrigin');await b.call('Page.reload',{'ignoreCache':True});await b.until(f"performance.timeOrigin!=={origin_time}&&typeof joined!=='undefined'&&joined&&state.me.appearance==='cloak'&&!$('hud').hidden")
        print('PASS two real sessions, user-selected garment, genuine movement frames, persistence after reload',flush=True)
        anchor=s.CATALOG.village['buildings'][0];x,y=anchor['x'],anchor['y']
        def find_point(front):
            signs=range(1,5) if front else range(-2,-7,-1)
            return next((math.floor(x+d),math.floor(y+k)) for k in signs for d in (0,1,-1) if s.walkable(math.floor(x+d)+.5,math.floor(y+k)+.5))
        for name,front in [('behind-inn',False),('in-front-of-inn',True)]:
            a,k=find_point(front);await at(a,k)
            order=await b.js("""(()=>{let calls=[];const draw=Vault.draw;Vault.draw=function(ctx,id,...args){calls.push(id);return draw(ctx,id,...args)};try{Scene.render(performance.now())}finally{Vault.draw=draw}return calls})()""")
            avatar=next(k for k in order if k.startswith('shield_idle-'));assert 'inn' in order
            assert (order.index('inn')<order.index(avatar))==front,(name,order)
            await screen(name)
        # Approach the actual inn on foot until the authoritative movement position stops advancing.
        a,k=find_point(True);await at(a,k)
        await b.js("keys.add('w')");await asyncio.sleep(.95);y1=await b.js('state.me.y');await asyncio.sleep(.42);y2=await b.js('state.me.y');await b.js("keys.delete('w')")
        assert abs(y1-y2)<.01 and not s.walkable(a+.5,y2-.24),(y1,y2)
        await screen('solid-inn-boundary');print('PASS player draws on both sides of the inn and stops against its painted footprint',flush=True)
        gate=next(o for o in s.WORLD['places'][30]['buildings'] if o['asset']=='fortgate' and abs(o['x']-560)<1)
        gx,gy=gate['x'],gate['y']
        assert s.walkable(gx,gy-.5) and not s.walkable(gx-gate['width']*.28,gy-.5)
        await at(gx,math.floor(gy)+2);await b.js("keys.add('w')");await asyncio.sleep(1.4);await b.js("keys.delete('w')")
        assert await b.js('state.me.y')<gy-1
        await screen('ironmarch-archway');print('PASS central opening in the Ironmarch barbican admits a walking character and rejects its stone pier',flush=True)
        # Select an existing real, server-generated log and a reachable observation point.
        key=location=None
        for cy in range(4,10):
            for cx in range(4,10):
                for feature,fx,fy in s.CATALOG.timber(cx,cy):
                    ax,ay=math.floor(fx)+.5,math.floor(fy)+1.5
                    if s.walkable(ax,ay) and s.landscape_state.nearby(s.CATALOG,dict(x=ax,y=ay))==feature:key=feature;location=(ax,ay);break
                if key:break
            if key:break
        assert key;assert request('clear-timber',dict(feature=key))[0]==403
        await at(*location);await b.until("!$('clearTimber').hidden");await screen('fallen-timber-before')
        await b.click('clearTimber')
        origin=f'{int(location[0])//64},{int(location[1])//64}'
        await b.until("state.revision===1 && chunks.has("+json.dumps(origin)+") && $('streamStatus').hidden && ![...chunks.values()].some(q=>q.objects.some(o=>o.featureId==="+json.dumps(key)+"))")
        await asyncio.sleep(.2)
        assert request('clear-timber',dict(feature=key))[0]==409
        assert request('session',{})[1]['revision']==1
        await screen('fallen-timber-after')
        db=s.DB.execute('PRAGMA database_list').fetchone()[2]
        with s.LOCK:s.DB.close();s.init(db)
        assert key in s.CATALOG.removed and request('session',{})[1]['revision']==1
        assert not b.errors,b.errors
        print('PASS remote clearing rejected; local clearing removed the rendered object, synchronized both users, rejected repeat and survived reopening SQLite',flush=True)
if __name__=='__main__':
    harness.run=run;asyncio.run(harness.main())
