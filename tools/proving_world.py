"""Extend the saved continental field with a tidal basin, mining galleries and nine royal seats."""
import json,math,zlib
from pathlib import Path
import numpy as np
from PIL import Image,ImageDraw
from scipy.ndimage import distance_transform_edt,binary_dilation
from tools.access import stitch
from tools.patrols import bake
NAMES=['The Cider Court','Reed Crown Hall','Admiralty Castle','The Foresters’ Moot','Granary Hall','The Basalt Keep','March Citadel','Linden Palace','The River Council']
def extend(t,p,w):
    if 'royalSeats' in w:raise ValueError('Districts already applied')
    h,width=t.shape;places=w['places'];realms=w['realms'];w['royalSeats']=[]
    realms[2].update(tradition='Harbor guilds',biome='tidal coast',description='Greyhaven pilots guide merchant convoys between the lighthouse islands and the fishing coves.')
    realms[6].update(tradition='Ironmasters',biome='iron highlands',description='Cliff-side adits feed the smelting yards and charcoal forges of the March.')
    def erase(place,l,u,r,b):
        for group in ('buildings','props','actors'):
            place[group]=[o for o in place[group] if not (l<=o['x']<=r and u<=o['y']<=b)]
    def put(place,key,x,y,size,foot=None,group='props',**kw):
        o=dict(asset=key,x=round(x,2),y=round(y,2),width=size,**kw)
        if foot:o['foot']=foot
        place[group].append(o);return o
    def house(place,key,x,y,size):return put(place,key,x,y,size,[round(size*.7,2),round(size*.17,2)],'buildings')
    def actor(place,x,y):place['actors'].append(dict(asset='walker',x=x,y=y,height=1.2,travel=2,action='walk'))
    def street(points,code,width_px):
        xs,ys=zip(*points);l,u=min(xs)-width_px,min(ys)-width_px;r,b=max(xs)+width_px+1,max(ys)+width_px+1
        view=t[u:b,l:r];im=Image.fromarray(view.copy());ImageDraw.Draw(im).line([(x-l,y-u) for x,y in points],fill=code,width=width_px,joint='curve');view[:]=np.asarray(im)
    for r in realms:
        k=r['id'];site=places[k*5];cx,cy=r['x'],r['y'];ox=[0,5,-7,-2,0,2,0,-1,-3][k];x,y=cx+ox,cy-5
        erase(site,x-9,y-10,x+9,y+1)
        street([(cx,cy),(x,y+2),(x,y-4)],14,3)
        key=['hall','manor','pg-quaygate','foresterhouse','hall','barbican','fortgate','manor','longhouse'][k]
        for side in (-1,1):
            house(site,'tower' if k in (2,5,6) else ('watch' if k in (0,3,8) else 'tower'),x+side*6.6,y-1.9,3.8)
            for i in range(2):put(site,'wall',x+side*(3.5+i*1.65),y-.65,1.95,[1.7,.38])
            put(site,'banner',x+side*2.3,y+.2,1.0)
        house(site,key,x,y-2,8.3 if k!=2 else 9.4)
        if key not in ('barbican','fortgate','pg-quaygate'):house(site,'gatehouse',x,y+.05,4.2)
        site['districts'].append(dict(name=NAMES[k],x=x,y=y));w['royalSeats'].append(dict(name=NAMES[k],realm=k,x=x,y=y+1,main=key))
        w['landmarks'].append(dict(name=NAMES[k],x=x,y=y+1))
    from tools.market_streets import compose
    compose(t,w)
    # Coast follows the north trade road and the east-bank river. Protect pre-existing public crossings.
    west,north,east,south=2535,327,2780,536
    yy,xx=np.mgrid[north:south,west:east];poly=[(2565,483),(2573,471),(2588,468),(2585,451),(2601,441),(2581,419),(2567,391),(2580,357),(2611,345),(2648,348),(2680,338),(2725,351),(2744,373),(2737,396),(2718,413),(2723,432),(2700,451),(2698,473),(2681,488),(2658,496),(2629,507),(2609,516),(2595,502),(2574,497),(2565,494)]
    mask=Image.new('1',(east-west,south-north));ImageDraw.Draw(mask).polygon([(x-west,y-north) for x,y in poly],fill=1)
    core=np.asarray(mask,bool);signed=distance_transform_edt(core)-distance_transform_edt(~core)
    depth=signed+1.5*np.sin(xx*.24+yy*.17)+1.4*np.cos(yy*.31)
    for x,y,rx,ry in [(2645,430,14,9),(2680,390,9,15),(2710,361,4,4)]:
        isle=(np.sqrt(((xx-x)/rx)**2+((yy-y)/ry)**2)-1)*min(rx,ry)
        depth=np.minimum(depth,isle+.8*np.sin(yy*.49))
    v=t[north:south,west:east];preserve=binary_dilation(np.isin(v,[5]),iterations=6)
    coast=(depth>=-2.6)&~preserve
    v[coast]=24;v[coast&(depth>0)]=23;v[coast&(depth>2.3)]=22
    # Remove superseded dry-land scenery at the new tide line.
    for site in places:
        if site['realm']!=2:continue
        for group in ('buildings','props','actors'):
            site[group]=[o for o in site[group] if t[int(o['y']),int(o['x'])] not in (22,23,24)]
    cap=places[10];cx,cy=cap['x'],cap['y'];cap['districts'][0]['name']='Admiralty Quay'
    erase(cap,cx-7,cy+5,cx,cy+10)
    erase(cap,cx+1,cy-8,cx+18,cy+10)
    street([(cx-4,cy+2),(cx+1,cy+1),(cx+5,cy-1)],14,3)
    for key,dx,dy,size in [('pg-fishmarket',1.6,-2,4.4),('pg-lighthouse',5.8,-5,4.4),('pg-inn',-4,7.4,5.8),('pg-cottage',2.5,8.1,4.65),('pg-pier',8,.8,4),('pg-skiff',11,3.9,3.7),('pg-trader',16,-.4,6.4),('pg-crate',5,1,.85),('pg-cask',6,1.5,.65),('pg-reeds',7,6,1.2)]:
        if key in ('pg-fishmarket','pg-inn','pg-cottage','pg-lighthouse'):house(cap,key,cx+dx,cy+dy,size)
        else:put(cap,key,cx+dx,cy+dy,size)
    street([(cx+5,cy-1),(cx+8,cy-1)],14,1)
    for i,(x,y,label) in enumerate([(2645,430,'Lantern Isle'),(2680,390,'North Needle'),(2575,352,'Saltmarsh Cove')]):
        island=i<2
        if island:
            t[y-4:y+4,x-5:x+5]=0
        host=dict(id=len(places),realm=2,name=label,x=x,y=y,kind='ferry landing',extent=12,buildings=[],props=[],actors=[],districts=[dict(name=label,x=x,y=y)],accessMode='sea' if island else 'land')
        places.append(host);street([(x-3,y+1),(x,y),(x+4,y+1)],14,3)
        for key,dx,dy,sz in [('pg-lighthouse' if i!=2 else 'pg-inn',-2,-2,4.9),('pg-cottage',4,-1,4.2),('pg-fishmarket',-5,4.8,3.5)]:house(host,key,x+dx,y+dy,sz)
        # Select a coast-facing dock edge and mooring from the actual depths.
        cells=[(a,b) for a in range(x-20,x+21) for b in range(y-20,y+21) if t[b,a]==23]
        if cells:
            a,b=min(cells,key=lambda q:math.dist(q,(x+2,y+6)));put(host,'pg-pier',a+.5,b+.5,3.5)
            water=[(u,v) for u in range(a-7,a+8) for v in range(b-7,b+8) if t[v,u]==22]
            if water:
                u,v=min(water,key=lambda q:math.dist(q,(a+2,b+2)));put(host,'pg-skiff',u+.5,v+.5,3.65)
        actor(host,x+.5,y+1.5);w['services'].append(dict(a=10 if i!=1 else 58,b=host['id'],kind='ferry',seconds=7+i*2))
    for x,y,name in [(2601,445,'The Slipways'),(2700,448,'Kittiwake Strand')]:
        options=[(a,b) for a in range(x-20,x+21) for b in range(y-20,y+21) if t[b,a]==24]
        x,y=min(options,key=lambda q:math.dist(q,(x,y)));w['landmarks'].append(dict(name=name,x=x,y=y))
        for j,key in enumerate(['pg-cask','pg-skiff','pg-crate','pg-reeds','log']):put(cap,key,x-4+j*1.7,y+1+(j%2),[.8,3.8,1,.9,2.2][j])
    from tools.harbors import finish
    finish(t,w,house,put,actor,street)
    # Quarry streets connect the mouth to an ore cart, hearth and storehouse.
    mines=[]
    for idx in [30,31,32,34]:
        site=places[idx];ox,oy=site['x'],site['y'];x,y=(ox+6,oy+5) if idx==30 else (ox+7,oy-1)
        erase(site,x-4,y-4,x+14,y+6)
        street([(ox,oy),(x-3,y+1),(x+3,y+2),(x+13,y+1)],19,3)
        for j in range(5):put(site,'pg-rail',x+j*1.35,y+1.6,1.36,deck=True)
        house(site,'pg-mine',x,y,5.1);house(site,'pg-forge',x+10,y-.4,4.6)
        house(site,'pg-smelter' if idx%2==0 else 'pg-foundry',x+11,y+5.7,3.6)
        put(site,'pg-cart',x+4.4,y+1.7,2.05);put(site,'pg-ore',x+3.5,y-.25,2.35,[1.2,.5])
        put(site,'pg-lamp',x-2.7,y+.5,1.05);put(site,'pg-torch',x+8,y+.8,.65)
        put(site,'pg-crate',x+7.9,y+2.8,1);actor(site,x+6,y+2.6)
        label=['March Deep','Copper Adit','Redmoor Smelting Yard','Hammer Quarry'][[30,31,32,34].index(idx)]
        w['landmarks'].append(dict(name=label,x=x,y=y+1));mines.append([x+.5,y+1.5])
    # A walkable gallery inside an existing massif, reached only through its corresponding mouth.
    x,y=324,2109
    t[y-19:y+17,x-29:x+30]=27;t[y-6:y+6,x-15:x+16]=25;t[y-9:y-3,x+4:x+13]=25
    mine=places[30];w['galleries']=[dict(name='March Deep · lower gallery',entrance=mines[0],exit=[x-12+.5,y+.5])]
    w['galleries'][0]['bounds']=[x-29,y-19,x+30,y+17]
    # Large slate ledges follow the excavated chamber's irregular wall; timber bays mark the tramway.
    for row in (-1,1):
        for j in range(12):
            px=x-15+j*2.75;py=y+(-6.1 if row<0 else 7.5)+(j%3)*.32
            if row<0 and x+3<px<x+14:py-=3.2
            put(mine,'pg-caverock' if j%4 else 'pg-stalagmites',px,py,3.65+(j%3)*.33)
    for side in (-1,1):
        for j in range(6):
            px=x+side*(16.85+(j%3)*.28);py=y-5.3+j*2.65
            put(mine,'pg-stalagmites' if j in (1,4) else 'pg-caverock',px,py,3.2+(j%2)*.75)
    put(mine,'pg-lamp',x-13.6,y-1,1.35)
    for dx in (-10,-3,5,12):put(mine,'pg-beam',x+dx,y-2.5,3.0)
    put(mine,'pg-cavebench',x+8,y-5.1,2.25,[1.5,.45]);put(mine,'pg-pit-boards',x-5,y+3.3,1.85,[1.2,.35])
    for j in range(18):put(mine,'pg-rail',x-12+j*1.35,y+1.5,1.36,deck=True)
    for dx,dy in [(-8,-4),(2,-3),(10,-7),(12,3),(-10,4)]:put(mine,'pg-ore',x+dx,y+dy,2.6,[1,.5])
    for dx in (-11,-1,10):put(mine,'pg-torch',x+dx,y-2,1)
    put(mine,'pg-cart',x+4,y+1.6,2.05)
    mainland=[s for s in places if s.get('accessMode')!='sea']
    from tools import access
    stitch(t,{**w,'places':mainland})
    invalid=np.isin(t,[1,4,5,7,8,9,10,14,16,17,18,19,20,21,22,23,24,25,26,27])
    w['reservePlots']=[q for q in w['reservePlots'] if not invalid[q[1]:q[1]+50,q[0]:q[0]+50].any()]
    w['walkable']=int((~np.isin(t,[8,9,16,22,27])).sum())
def save(root,t,p,w):
    from tools.cartography import build_atlas
    root.joinpath('terrain.bin').write_bytes(zlib.compress(t.tobytes(),9))
    root.joinpath('world.json').write_text(json.dumps(w,separators=(',',':')))
    paths=bake(w,t.tobytes(),p.tobytes());root.joinpath('patrols.json').write_text(json.dumps(paths,separators=(',',':')))
    build_atlas(t,p,w,root)
