"""Live local game QA. Uses Chromium and the DevTools protocol, never a mocked API or rendered scene."""
import asyncio,base64,hashlib,io,json,os,shutil,socket,subprocess,tempfile,time,urllib.request
from pathlib import Path
from threading import Thread
from http.server import ThreadingHTTPServer
import websockets
from PIL import Image
import server
ROOT=Path(__file__).resolve().parent
OUT=ROOT/'evidence'
class Browser:
    def __init__(self,ws):
        self.ws=ws;self.seq=0;self.errors=[]
    async def call(self,method,params=None):
        self.seq+=1
        await self.ws.send(json.dumps(dict(id=self.seq,method=method,params=params or {})))
        while True:
            msg=json.loads(await asyncio.wait_for(self.ws.recv(),20))
            if msg.get('method')=='Runtime.exceptionThrown':
                self.errors.append(msg['params']['exceptionDetails'].get('exception',{}).get('description','JavaScript exception'))
            if msg.get('id')!=self.seq:continue
            if 'error' in msg:raise RuntimeError((method,msg['error']))
            return msg.get('result',{})
    async def js(self,script):
        r=await self.call('Runtime.evaluate',dict(expression=script,awaitPromise=True,returnByValue=True))
        if 'exceptionDetails' in r:raise RuntimeError(r['exceptionDetails'])
        return r['result'].get('value')
    async def until(self,expression,seconds=12):
        start=time.monotonic()
        while time.monotonic()-start<seconds:
            if await self.js(expression):return
            await asyncio.sleep(.08)
        raise AssertionError(expression+' | '+str(await self.js('document.body.innerText')))
    async def click(self,id):
        ok=await self.js("""(()=>{const e=document.getElementById(%s);if(!e||!e.getClientRects().length||e.disabled)return false;e.click();return true;})()"""%json.dumps(id))
        assert ok,id
    async def key(self,k,down=True):
        code={'m':'KeyM','d':'KeyD','t':'KeyT','Escape':'Escape'}[k]
        if os.environ.get('NINE_REALMS_TEST_DOM_KEYS')=='1':
            await self.js("window.dispatchEvent(new KeyboardEvent("+json.dumps('keydown' if down else 'keyup')+",{key:"+json.dumps(k)+",code:"+json.dumps(code)+",bubbles:true,cancelable:true}))")
            return
        await self.call('Input.dispatchKeyEvent',dict(type='keyDown' if down else 'keyUp',key=k,code=code,windowsVirtualKeyCode=27 if k=='Escape' else ord(k.upper())))
    async def screen(self,n=None):
        r=await self.call('Page.captureScreenshot',{'format':'png'})
        data=base64.b64decode(r['data'])
        if n:(OUT/(n+'.png')).write_bytes(data)
        return data
    async def viewport(self,w,h,mobile=False):
        await self.call('Emulation.setDeviceMetricsOverride',dict(width=w,height=h,deviceScaleFactor=1,mobile=mobile))
        await self.call('Emulation.setTouchEmulationEnabled',dict(enabled=mobile))
def check(v,description):
    assert v,description
    print('PASS',description,flush=True)
async def run(target,base):
    wsurl=json.load(urllib.request.urlopen(target+'/json/list'))[0]['webSocketDebuggerUrl']
    async with websockets.connect(wsurl,ping_interval=None,max_size=32*1024**2) as ws:
        b=Browser(ws);await b.call('Runtime.enable');await b.call('Page.enable')
        await b.viewport(1440,900);await b.call('Page.navigate',{'url':base})
        await b.until("document.getElementById('login')&&!document.getElementById('login').hidden")
        print('ENGINE',await b.js('navigator.userAgent'),flush=True)
        await b.screen('sign-in');await b.click('createTab')
        await b.js("document.getElementById('username').value='Maren';document.getElementById('password').value='village-qa-password'")
        await b.click('submit');await b.until("joined && !document.getElementById('hud').hidden && Scene.cacheSize()>5")
        check(await b.js("state.stop===1&&!state.inspector&&document.getElementById('teleport').hidden"),'ordinary account registers from the actual start screen and arrives without inspector controls')
        await b.screen('alder-vale')
        x=await b.js('state.me.x');await b.key('d');await asyncio.sleep(.55);await b.key('d',False);await asyncio.sleep(.2)
        check(await b.js('state.me.x')>x+1,'keyboard movement changes the authoritative server coordinate')
        z=await b.js('zoom');await b.click('zoomIn');check(await b.js('zoom')>z,'camera zoom changes the active game viewport');await b.click('zoomOut')
        await b.click('miniOpen');await b.until("mapOpen && document.getElementById('atlas').width>1")
        await b.screen('atlas-open')
        atlas=await b.js("document.getElementById('atlas').toDataURL('image/png').split(',')[1]")
        (OUT/'continental-atlas.png').write_bytes(base64.b64decode(atlas))
        first=await b.js('mapView.s');await b.click('atlasPlus');check(await b.js('mapView.s')>first,'atlas zoom changes live map scale');await b.click('atlasReset')
        await b.click('atlasBorders');check(await b.js('!showBorders'),'physical atlas view hides political borders');await b.click('atlasBorders')
        await b.js("document.getElementById('mapPlace').value='290,270';document.getElementById('mapPlace').dispatchEvent(new Event('change'))")
        await b.until("document.getElementById('destName').textContent==='Alder Vale' && document.getElementById('culture').textContent.length>5")
        check(True,'keyboard-accessible place selector resolves map coordinates and kingdom context')
        await b.key('Escape');await b.key('Escape',False);await b.until('!mapOpen')
        # Inspector is an explicit server grant after registration of an existing account.
        server.INSPECTORS.add('maren');await b.until('state.inspector')
        async def inspect(x,y):
            await b.click('miniOpen');await b.until('mapOpen')
            await b.js(f'selectDest({x},{y})');await b.until("!document.getElementById('teleport').disabled")
            await b.click('teleport');await b.until('!mapOpen')
            await b.until(f'Math.abs(state.me.x-({x}+.5))<1 && Math.abs(state.me.y-({y}+.5))<1')
            await asyncio.sleep(.25)
        await b.click('miniOpen');await b.js('selectDest(0,0)');await b.until("document.getElementById('mapError').textContent.includes('Impassable')")
        check(await b.js("document.getElementById('teleport').disabled"),'atlas rejects the mountain perimeter before dispatch');await b.click('atlasClose')
        await inspect(302,273)
        await b.until("document.getElementById('toast').hidden",6)
        await b.screen('bridge-deck')
        projected=await b.js("""(()=>{const original=Vault.draw;let clipped=0;
        try{Vault.draw=function(c,k,...args){if(k==='footbridge-front')clipped++;return original.call(this,c,k,...args);};Scene.render(performance.now());}
        finally{Vault.draw=original;}return clipped;})()""")
        check(projected>0,'real player on bridge renders against the source-pixel foreground rail')
        await inspect(298,273);await b.until("document.getElementById('toast').hidden",6);await b.screen('candle-beck')
        # Observe keys actually submitted to the real canvas painter through several animation cycles.
        await b.js("window.observedFrames=new Set();window.originalDraw=Vault.draw;Vault.draw=function(c,k,...args){window.observedFrames.add(k);return window.originalDraw.call(this,c,k,...args)}")
        frames=[]
        for i in range(15):
            raw=await b.screen();im=Image.open(io.BytesIO(raw)).convert('RGB');im.thumbnail((720,450));frames.append(im);await asyncio.sleep(.20)
        # The pasture lies beyond the river camera. Observe the visible animals at their real location.
        pasture=next(o for o in server.CATALOG.village['actors'] if o['asset']=='sheep')
        near=server.landing(int(pasture['x'])+1.5,int(pasture['y'])+2.5)
        await inspect(int(near[0]),int(near[1]))
        await b.until("Array.from(window.observedFrames).filter(k=>/^sheep[0-3]$/.test(k)).length>=3",8)
        await b.screen('alder-pasture')
        rain=await b.js("""(()=>{const weatherFrames=new Set(),record=Vault.draw;Vault.draw=function(c,k,...args){if(k.startsWith('rain'))weatherFrames.add(k);return record.call(this,c,k,...args);};
        try{const base=3*56000+224000*Math.ceil((clockOffset+performance.now())/224000)-clockOffset;for(let n=0;n<8;n++)Scene.render(base+n*32);}finally{Vault.draw=record;}
        return [...weatherFrames].sort();})()""")
        check(len(rain)==8,'all eight real rain frames draw during an explicit wet-weather clock sample')
        await b.js("Vault.draw=window.originalDraw")
        check(await b.js("(()=>{try{Vault.record('unregistered-symbol');return false}catch(e){return true}})()"),'renderer rejects an unknown sprite key')
        check(await b.js("(()=>{try{Vault.record('panel');return false}catch(e){return true}})()"),'renderer rejects reference-only art with baked control text')
        for seq in ['unarmed_walk-','peck','sheep','dog','ripple','leafdrift']:
            values=await b.js('Array.from(window.observedFrames).filter(k=>k.startsWith('+json.dumps(seq)+')).sort()')
            print('PLAYBACK',seq,values,flush=True)
            if seq in ['unarmed_walk-','peck','sheep','dog','ripple']:check(len(values)>=2,seq+' advances through multiple actual atlas frames while displayed')
        frames[0].save(OUT/'village-playback.webp',save_all=True,append_images=frames[1:],duration=280,loop=0,quality=78)
        await inspect(290,270)
        # Measure the running renderer with the visible market, network polling and actual cache enabled.
        timings=await b.js("""new Promise(resolve=>{const a=[];let prev=0;function next(t){if(prev)a.push(t-prev);prev=t;if(a.length>=90){a.sort((x,y)=>x-y);resolve({count:a.length,p50:a[45],p95:a[85],max:a[89],terrainPatches:Scene.cacheSize(),streamedChunks:chunks.size});}else requestAnimationFrame(next);}requestAnimationFrame(next);})""")
        print('FRAME SAMPLE',json.dumps(timings),flush=True)
        await b.viewport(390,844,True);await asyncio.sleep(.45)
        check(await b.js('document.documentElement.scrollWidth<=innerWidth'),'390 × 844 village viewport has no horizontal overflow');await b.until("!document.getElementById('touch').hidden")
        await b.until("document.getElementById('toast').hidden",6)
        await b.screen('mobile-village')
        rect=await b.js("(()=>{const r=document.querySelector('[data-dir=d]').getBoundingClientRect();return [r.x+r.width/2,r.y+r.height/2]})()")
        start=await b.js('state.me.x')
        await b.call('Input.dispatchTouchEvent',dict(type='touchStart',touchPoints=[dict(x=rect[0],y=rect[1])]))
        await asyncio.sleep(.45)
        await b.call('Input.dispatchTouchEvent',dict(type='touchEnd',touchPoints=[]))
        await asyncio.sleep(.2);check(await b.js('state.me.x')>start+.5,'emulated touch presses the right control and moves the server-side character')
        await inspect(290,270);await b.until("document.getElementById('toast').hidden",6)
        await b.click('miniOpen');await asyncio.sleep(.3);await b.screen('mobile-atlas')
        check(await b.js("document.getElementById('atlas').getBoundingClientRect().height>120 && document.getElementById('atlasClose').getBoundingClientRect().right<=innerWidth"),'mobile atlas map and close control are reachable');await b.click('atlasClose')
        await b.viewport(1440,900);await b.click('travelOpen');await b.until("document.getElementById('routes').children.length>0");await b.screen('passage')
        await b.js("document.getElementById('routes').querySelector('button').click()");await b.until('!!state.journey')
        await b.until('state.stop===0 && !state.journey',20);check(True,'live passage control completes a timed coach journey to Alderreach')
        await b.click('travelClose');await b.until("Scene.stats().characters.some(p=>p.local && p.key.startsWith('unarmed_idle-') && Math.abs(p.x-world.realms[0].x)<3)")
        await inspect(290,270);previous=await b.js('performance.timeOrigin');await b.call('Page.reload',{'ignoreCache':True})
        await b.until(f'performance.timeOrigin!=={previous} && typeof joined!=="undefined" && joined && state.stop===1 && !$("hud").hidden')
        check(True,'session cookie and saved position restore after a true page reload')
        await b.click('logout');await b.until("!document.getElementById('login').hidden && !joined")
        await b.js("document.getElementById('username').value='Maren';document.getElementById('password').value='incorrect-local-password'");await b.click('submit')
        await b.until("document.getElementById('authError').textContent.includes('Incorrect')")
        check(True,'failed sign-in leaves a usable form with a visible error')
        FaultOnce.damage=True
        await b.call('Page.reload',{'ignoreCache':True})
        await b.until("document.getElementById('loadStatus')?.textContent.includes('integrity check')")
        await b.js("document.querySelector('#loading button').click()")
        await b.until("document.getElementById('login') && !document.getElementById('login').hidden && typeof ready!=='undefined' && ready")
        check(True,'a deliberately damaged artwork response blocks rendering and Retry restores a valid load')
        check(not b.errors,'browser reports no uncaught runtime errors: '+str(b.errors))
class FaultOnce(server.Handler):
    damage=False
    def do_GET(self):
        if self.path=='/assets/vault.png' and type(self).damage:
            type(self).damage=False
            self.send_response(200);self.send_header('Content-Type','image/png');self.end_headers();self.wfile.write(b'QA damaged response');return
        return super().do_GET()
async def main():
    OUT.mkdir(exist_ok=True);server.verify_installation()
    with tempfile.TemporaryDirectory() as tmp:
        server.init(str(Path(tmp)/'browser.sqlite3'));server.INSPECTORS.clear()
        h=ThreadingHTTPServer(('127.0.0.1',0),FaultOnce);Thread(target=h.serve_forever,daemon=True).start()
        base='http://127.0.0.1:'+str(h.server_port)+'/';proc=None
        try:
            target=os.environ.get('NINE_REALMS_TEST_CDP')
            if not target:
                binary=os.environ.get('NINE_REALMS_CHROME') or shutil.which('chromium') or shutil.which('google-chrome')
                if not binary:raise RuntimeError('Set NINE_REALMS_CHROME to a desktop Chromium executable.')
                sock=socket.socket();sock.bind(('127.0.0.1',0));port=sock.getsockname()[1];sock.close()
                proc=subprocess.Popen([binary,'--headless','--disable-gpu','--no-first-run','--no-sandbox','--user-data-dir='+str(Path(tmp)/'chrome'),'--remote-debugging-port='+str(port),'about:blank'])
                target='http://127.0.0.1:'+str(port)
                for _ in range(100):
                    try:
                        if json.load(urllib.request.urlopen(target+'/json/list',timeout=1)):break
                    except OSError:pass
                    if proc.poll() is not None:raise RuntimeError('Chromium did not start.')
                    await asyncio.sleep(.1)
            await run(target,base)
        finally:
            if proc:proc.terminate();proc.wait(timeout=10)
            h.shutdown();h.server_close();server.DB.close()
if __name__=='__main__':asyncio.run(main())
