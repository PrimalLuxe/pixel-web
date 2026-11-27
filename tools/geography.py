"""Extend the Atlas's canonical tile field. Tile codes are simulation data, never painted game art."""
import math
import numpy as np
from scipy.ndimage import distance_transform_edt
from PIL import Image, ImageDraw
CULTURES=[
 ('Alderreach','Orchard commons','The alder villages share cider presses, sheep runs and weekly market greens.','orchard'),
 ('Vellmere','Lake ferrymen','Fishing households maintain reed channels and ferry approaches.','fen'),
 ('Greyhaven','Highland drovers','Ridge clans meet at stone drove roads above the pine woods.','highland'),
 ('Westridge','Woodland foresters','Managed oak coppices divide the timber settlements.','woodland'),
 ('Hearthwick','Grain cooperatives','Threshing yards and shared granaries surround the coach roads.','grain'),
 ('Stoneward','Stonecutters','Quarry hamlets maintain the eastern escarpment roads.','quarry'),
 ('Ironmarch','March wardens','Watch villages maintain signal posts above the southern passes.','march'),
 ('Crownwell','Garden guilds','Orchards and market gardens cluster around the sheltered lake.','garden'),
 ('Farbrook','River pilots','Boat landings and pasture hamlets follow the broken wetland shores.','wetland')]
def establish(terrain,prov,meta):
    h,w=terrain.shape
    y,x=np.ogrid[:h,:w]
    places=meta['places']; realms=meta['realms']
    for realm,(_,tradition,description,biome) in zip(realms,CULTURES):
        realm.update(tradition=tradition,description=description,biome=biome)
    # Weighted river basins and irregular ridge-side marches, pinned to established town centers.
    wx=x+110*np.sin(y/218)+49*np.sin((x+y)/166)
    wy=y+105*np.sin(x/288)+42*np.cos((x-2*y)/272)
    def warp(a,b):return a+110*math.sin(b/218)+49*math.sin((a+b)/166), b+105*math.sin(a/288)+42*math.cos((a-2*b)/272)
    spurs=[(925,485),(1680,750),(2205,790),(855,1120),(1120,1410),(2295,1705),(1035,1775),(1815,1585),(2105,2030)]
    best=np.full((h,w),np.inf,np.float32);crowns=np.zeros((h,w),np.uint8)
    for r,spur in zip(realms,spurs):
        dist=np.full((h,w),np.inf,np.float32)
        for a,b in [(p['x'],p['y']) for p in places if p['realm']==r['id']]+[spur]:
            u,v=warp(a,b);dist=np.minimum(dist,((wx-u)**2+(wy-v)**2).astype(np.float32))
        take=dist<best;crowns[take]=r['id'];best[take]=dist[take]
    best.fill(np.inf)
    for p in meta['provinces']:
        a,b=warp(p['x'],p['y']);d=(wx-a)**2+(wy-b)**2
        take=(crowns==p['realm'])&(d<best);prov[take]=p['id'];best[take]=d[take]
    for p in places:
        if p['kind']!='capital':
            p['kind']=['village','city','village','village'][(p['id']%5)-1]
    # Protect the historical routes and mountain ring. Vary land cover within large climatic districts.
    openland=np.isin(terrain,[0,2,3,6,11,12,13])
    patches=np.sin(x/73+y/96)+.7*np.cos(y/38-x/87)+.4*np.sin(x/19)
    terrain[openland & np.isin(crowns,[0,3,8]) & (patches>.53)]=2
    terrain[openland & np.isin(crowns,[2,5,6]) & (patches>1.14)]=13
    terrain[openland & np.isin(crowns,[3,8]) & (patches>1.33)]=12
    for p in places:
        if p['realm'] in (0,4,7):
            for n in range(3 if p['kind']=='capital' else 2):
                dx=38+12*n;dy=11+(n%2)*8
                a=terrain[p['y']+dy:p['y']+dy+5+n,p['x']+dx:p['x']+dx+9]
                a[np.isin(a,[0,2,6,11,12])]=7
    # Fort sites sit beside previously existing overland roads where kingdom territory changes.
    crossing=(crowns[:,1:]!=crowns[:,:-1]);border=np.zeros_like(terrain,bool);border[:,1:]=crossing;border[1:,:]|=crowns[1:,:]!=crowns[:-1,:]
    road_dist=distance_transform_edt(~border)
    for r in realms:
        ay,ax=np.where((road_dist<5)&(terrain==1)&(crowns==r['id']))
        if not len(ax):continue
        score=((ax-r['x'])**2+(ay-r['y'])**2).astype(float)
        for other in places[45:]:score[(ax-other['x'])**2+(ay-other['y'])**2<100**2]+=1e9
        idx=np.argmin(score);cx,cy=int(ax[idx]),int(ay[idx])
        offsets=[(6,0),(-6,0),(0,6),(0,-6),(8,6),(-8,-6)]
        b=[]
        for dx,dy in offsets:
            if np.isin(terrain[cy+dy-4:cy+dy+2,cx+dx-3:cx+dx+4],[1,4,5,8,9,14]).any():continue
            b.append(dict(x=cx+dx,y=cy+dy,kind='tower' if not b else 'hall'))
            if len(b)==2:break
        if not b:
            for dy in range(-14,15):
                for dx in range(-14,15):
                    if not np.isin(terrain[cy+dy-4:cy+dy+2,cx+dx-3:cx+dx+4],[1,4,5,8,9,14]).any():
                        b=[dict(x=cx+dx,y=cy+dy,kind='tower')];break
                if b:break
        places.append(dict(id=len(places),name=['Bramble Watch','The Reed Gate','Greybar Hold','Westfold Post','Grist Gate','Cairnwatch','Redthorn Watch','Linden Gate','The Marsh Watch'][r['id']],kind='border fort',realm=r['id'],x=cx,y=cy,buildings=b))
    meta['landmarks']=[dict(name=n,x=a,y=b) for n,a,b in [('Candle Beck',304,275),('Westmere',700,1510),('Lake of Reeds',1660,660),('The Blue Narrows',2360,820),('Linden Water',1330,1660),('Heron Mere',2600,1870),('Greyback Wall',113,700),('The Three Waters',2020,950)]]
    services=[]
    def connect(a,b,kind):
        distance=math.hypot(places[a]['x']-places[b]['x'],places[a]['y']-places[b]['y'])
        services.append(dict(a=a,b=b,kind=kind,seconds=max(3,min(28,round(distance/45)))))
    for r in realms:
        a=5*r['id']
        for b in range(a+1,a+5):connect(a,b,'coach')
        if r['id']%3<2:connect(a,a+5,'coach')
        if r['id']<6:connect(a,a+15,'coach')
    for cx,cy,name in [(1660,660,'Reedwater'),(1330,1660,'Linden')]:
        ids=[]
        for direction in [-1,1]:
            a=cx
            while terrain[cy,a] in (4,5):a+=direction
            a+=2*direction
            endpoint=dict(id=len(places),name=name+(' West Landing' if direction<0 else ' East Landing'),kind='ferry landing',realm=int(prov[cy,a]//4),x=a,y=cy,buildings=[])
            places.append(endpoint);ids.append(endpoint['id'])
            nearest=min(places[:45],key=lambda p:math.hypot(p['x']-a,p['y']-cy))
            connect(nearest['id'],ids[-1],'coach')
        connect(*ids,'ferry')
    for p in places[45:54]:connect(5*p['realm'],p['id'],'coach')
    # Explicit cliff faces and docking approaches are part of the geography, independent of scene approval.
    scarps=[('Whitehart Scarp',2271,487,84),('The Split Tor',2612,1290,69),('Cinder Steps',703,1860,62),('West Barrow Edge',623,441,45)]
    for name,sx,sy,length in scarps:
        pts=[(sx+j,sy+round(9*math.sin(j/18)+4*math.sin(j/7))) for j in range(length)]
        for a,b in pts:
            strip=terrain[b:b+3,a]
            strip[np.isin(strip,[0,2,3,6,11,12,13])]=16
        meta['landmarks'].append(dict(name=name,x=sx+length//2,y=pts[length//2][1]+4))
    # From each shore stop, find a dry approach to the existing road network.
    from collections import deque
    for port in places[54:58]:
        start=(port['x'],port['y']);queue=deque([start]);parents={start:None}
        while queue:
            current=queue.popleft();a,b=current
            if terrain[b,a] in (1,14):break
            for dx,dy in [(1,0),(-1,0),(0,1),(0,-1)]:
                q=(a+dx,b+dy)
                if q not in parents and 0<q[0]<w-1 and 0<q[1]<h-1 and terrain[q[1],q[0]] not in (4,5,8,9,16):
                    parents[q]=current;queue.append(q)
        else:raise ValueError('No ferry approach for '+port['name'])
        while current is not None:
            a,b=current
            for dx,dy in [(0,0),(1,0),(0,1)]:
                if terrain[b+dy,a+dx] not in (4,5,8,9,14,16):terrain[b+dy,a+dx]=1
            current=parents[current]
    meta['services']=services
    meta['benchmark']=1
    return terrain,prov,meta
