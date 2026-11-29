"""Capture actual world selection, before and after the arrival repair."""
import asyncio,base64,json,sys,urllib.request
from pathlib import Path
import websockets
import browser_test as h
async def run(target,base):
    url=json.load(urllib.request.urlopen(target+'/json/list'))[0]['webSocketDebuggerUrl']
    async with websockets.connect(url,max_size=32000000) as ws:
        b=h.Browser(ws)
        await b.call('Runtime.enable')
        await b.viewport(1280,800)
        await b.call('Page.navigate',{'url':base})
        await b.until("typeof ready!=='undefined'&&ready&&!$('login').hidden")
        await b.js("$('createTab').click();$('realmChoice').value=2;$('realmChoice').onchange()")
        await asyncio.sleep(2)
        await b.until("$('streamStatus').hidden")
        canvas=await b.js("cv.toDataURL('image/png').split(',')[1]")
        Path('evidence/audit/admiralty-canvas.png').write_bytes(base64.b64decode(canvas))
        pos=await b.js("[camera.x,camera.y,$('vistaName').textContent]")
        stem='after' if pos[0]>2000 else 'before'
        data=await b.call('Page.captureScreenshot',{'format':'jpeg','quality':90})
        Path('evidence/audit/'+stem+'.jpg').write_bytes(base64.b64decode(data['data']))
        assert stem=='after' and pos[2]=='Admiralty Quay',pos
        results=[]
        for realm in range(9):
            await b.js(f"$('realmChoice').value={realm};updatePreview()")
            await b.until("Math.abs(camera.x-previewPlace().x)<5&&Math.abs(camera.y-previewPlace().y)<1&&$('streamStatus').hidden")
            results.append(await b.js("[previewPlace().realm,$('vistaName').textContent,$('realmValue').textContent]"))
        await b.js("post('register',{username:'ArrivalTester',password:'local-audit-account',realm:2}).then(enter)")
        await b.until("joined&&$('loading').hidden")
        await b.click('guideOpen');await b.until("$('guide').open")
        await b.js("$('guide').querySelector('button').click()");await b.until("!$('guide').open")
        assert await b.js("$('motionReview').hidden")
        await b.click('miniOpen')
        await b.js("$('placeSearch').value='unlikely-destination';filterPlaces()")
        assert await b.js("$('mapPlace').disabled")
        await b.js("$('placeSearch').value='Greyhaven';filterPlaces()")
        assert await b.js("$('mapPlace').options.length>1")
        await b.click('atlasHere');await b.click('atlasClose')
        h.server.INSPECTORS.add('arrivaltester')
        await b.until("state.inspector");await b.click('guideOpen')
        await b.click('clipStep')
        assert 'frame 2' in await b.js("$('frameInfo').textContent")
        await b.click('clipPlay');await asyncio.sleep(.25);await b.click('clipPlay')
        await b.js("$('guide').querySelector('button').click()")
        print('PASS atlas filtering and inspection-only motion playback and frame stepping')
        assert await b.js("fetch('/assets/arrival/admiralty.png').then(r=>r.ok)")
        await b.js("post('dress',{appearance:'cloak'}).then(s=>accept(s))")
        assert await b.js("post('tick',{dx:1,dy:0,run:true}).then(s=>s.me.appearance==='cloak'&&!s.me.running)")
        print('PASS guide, shipped loading capture and server shield pace')
        assert len({r[1] for r in results})==9 and not b.errors
        Path('evidence/audit/realm-previews.json').write_text(json.dumps(results,indent=2))
        print('PASS all nine live arrival previews, distinct destinations and actual loaded chunks',flush=True)
if __name__=='__main__':h.run=run;asyncio.run(h.main())
