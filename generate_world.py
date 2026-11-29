"""Rebuild canonical continental geography and settlements from locked sources and original sites."""
import hashlib,json,zlib
from pathlib import Path
import numpy as np
from scipy.ndimage import binary_dilation
from tools.actors import fit as fit_actors
from tools.basins import landscape,LAKES,COURSES
from tools.roads import build
from tools.access import stitch
from tools.wildsites import build as wild_sites
from tools.geography import establish
from tools.districts import furnish
from tools.village import compose
from tools.precincts import author
from tools.cartography import build_atlas
ROOT=Path(__file__).resolve().parent
def compile_world():
    w,h=3072,2304
    meta=json.loads((ROOT/'tools/sites.json').read_text());places=meta['places']
    meta.update(width=w,height=h,tile=16,chunk=64,seed=937120,tiles=w*h,benchmark=1)
    t=landscape(w,h,places);province=np.zeros_like(t)
    for p in places:
        p['buildings']=[]
        if t[p['y'],p['x']] in (4,8,9):raise ValueError('Obstructed historical stop '+p['name'])
    routes,bridges=build(t,places)
    print(len(routes),'overland routes;',len(bridges),'new bridges',flush=True)
    t,province,meta=establish(t,province,meta)
    for p in places[:45]:
        if p['id']%5==4:p['kind']='town'
    meta['roads']=routes;meta['bridges']=bridges;meta['watersheds']=[dict(name=key,channel=pts,headwaterWidth=a,outletWidth=b) for key,pts,a,b in COURSES]
    compose(t,meta)
    deck=places[meta['benchmark']]['crossing'];home=places[meta['benchmark']]
    box=t[home['y']-36:home['y']+38,home['x']-42:home['x']+44]
    yy,xx=np.indices(box.shape);xx+=home['x']-42;yy+=home['y']-36
    legal=(np.abs(yy+.5-deck['y'])<=1.5)&(xx>=deck['channelLeft']-2)&(xx<=deck['channelRight']+1)
    for bridge in bridges:
        legal|=(np.abs(yy+.5-bridge['y'])<=1.5)&(xx>=bridge['left']-2)&(xx<=bridge['right']+1)
    box[(box==5)&~legal]=4
    furnish(t,meta);author(t,meta);stitch(t,meta)
    meta['landmarks']=[q for q in meta['landmarks'] if q['name'] not in ('The Three Waters','Greyback Wall')]
    candidates=[('Greyback lookout',2612,211,3),('Whitehart pine hollow',2410,530,12),('The Aster confluence',651,777,10),('The March sheep road',743,1844,1),('Hawthorn clearing',505,1210,2),('Chalk quarry',2600,1300,13),('The alder commons',460,556,2)]
    for name,cx,cy,code in candidates:
        y,x=np.where(t[max(0,cy-110):cy+111,max(0,cx-110):cx+111]==code)
        if len(x):
            i=np.argmin((x-110)**2+(y-110)**2);meta['landmarks'].append(dict(name=name,x=int(cx-110+x[i]),y=int(cy-110+y[i])))
    wild_sites(t,meta)
    fit_actors(t,province,meta)
    # Reserve intact, nonoverlapping 50-square plots away from existing settlements and transport.
    unavailable=np.isin(t,[1,4,5,8,9,10,14,16,17,18,19,7,20,21])
    for p in places:
        e=p['extent'];unavailable[p['y']-e:p['y']+e+1,p['x']-e:p['x']+e+1]=True
    for site in meta["wildSites"]:
        x,y=site["x"],site["y"];unavailable[y-12:y+13,x-12:x+13]=True
    plots=[]
    for y in range(50,h-50,50):
        for x in range(50,w-50,50):
            if not unavailable[y:y+50,x:x+50].any() and np.all(province[y:y+50,x:x+50]//4==province[y,x]//4):
                plots.append([x,y,int(province[y,x]//4)])
    meta['reservePlots']=plots;meta['walkable']=int(np.sum(~np.isin(t,[4,8,9,16])))
    from tools.proving_world import extend,save
    from tools.admiralty import compose as build_quay,sculpt_islands,open_eastern_sound,chart_passages,lay_shipwright_road
    extend(t,province,meta)
    build_quay(t,meta)
    sculpt_islands(t,meta)
    open_eastern_sound(t,meta)
    chart_passages(t,meta)
    lay_shipwright_road(t,meta)
    (ROOT/'provinces.bin').write_bytes(zlib.compress(province.tobytes(),9));save(ROOT,t,province,meta)
if __name__=='__main__':compile_world()
