"""Measure a fresh local page and movement traffic with the real HTTP server and software browser."""
import asyncio,json,os,time,urllib.request
from pathlib import Path
import websockets
import browser_test as harness
async def run(target,base):
    url=json.load(urllib.request.urlopen(target+'/json/list'))[0]['webSocketDebuggerUrl']
    async with websockets.connect(url,max_size=32*1024**2) as ws:
        b=harness.Browser(ws)
        await b.call('Page.enable');await b.call('Runtime.enable');await b.call('Network.enable')
        await b.call('Network.setCacheDisabled',{'cacheDisabled':True});await b.viewport(1280,800)
        await b.call('Page.addScriptToEvaluateOnNewDocument',{'source':"""window.nrReadyTime=null;function mark(){if(typeof ready!=='undefined'&&ready&&!document.getElementById('login').hidden){window.nrReadyTime=performance.now();return}requestAnimationFrame(mark)}requestAnimationFrame(mark);"""})
        await b.call('Page.navigate',{'url':base});await b.until('window.nrReadyTime>0')
        startup=await b.js("""(()=>{let e=performance.getEntriesByType('resource');return {readyMs:nrReadyTime,requests:e.length,encodedBodyBytes:e.reduce((s,q)=>s+q.encodedBodySize,0),userAgent:navigator.userAgent}})()""")
        await b.js("post('register',{username:'ProfileRider',password:'local-profile-password',realm:2}).then(enter)")
        await b.until("joined&&Scene.stats().characters.some(c=>c.local)&&$('streamStatus').hidden")
        await b.js("performance.clearResourceTimings();keys.add('s')");start=time.monotonic();await asyncio.sleep(2);await b.js("keys.delete('s')")
        await asyncio.sleep(2)
        traffic=await b.js("""(()=>{let r=performance.getEntriesByType('resource');let a=r.filter(e=>e.name.endsWith('/api/tick'));return {tickResponses:a.length,tickEncodedBodyBytes:a.reduce((s,e)=>s+e.encodedBodySize,0),allEncodedBodyBytes:r.reduce((s,e)=>s+e.encodedBodySize,0),chunks:chunks.size,terrainPatches:Scene.cacheSize()}})()""")
        heap=await b.call('Runtime.getHeapUsage')
        out=dict(startup=startup,sampleSeconds=round(time.monotonic()-start,3),network=traffic,browserJSHeapBytes=heap,
                 conditions='one loopback server, one local desktop software browser, 1280 x 800, disabled HTTP cache, default zoom')
        rss=Path('/proc/self/status')
        if rss.exists():out['serverAndTestHarnessPeakRssKiB']=int(next(l for l in rss.read_text().splitlines() if l.startswith('VmHWM:')).split()[1])
        assert startup['readyMs']>0 and traffic['tickResponses']>2 and heap['usedSize']>0 and not b.errors
        dest=Path(__file__).resolve().parent/'evidence/proving/runtime-profile.json';dest.write_text(json.dumps(out,indent=2));print(json.dumps(out),flush=True)
if __name__=='__main__':harness.run=run;asyncio.run(harness.main())
