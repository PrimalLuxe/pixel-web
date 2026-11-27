"""Terrain-cost road network. A graph edge across water must own two dry banks and a real deck."""
from dataclasses import dataclass
import numpy as np
from PIL import Image,ImageDraw
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import dijkstra
from scipy.ndimage import distance_transform_edt
STEP=4
def build(t,places):
    h,w=t.shape;sy,sx=h//STEP,w//STEP;yy,xx=np.indices((sy,sx));nodes=np.arange(sy*sx).reshape(sy,sx)
    blocked=np.isin(t,[4,8,9,16]);land=~blocked.reshape(sy,STEP,sx,STEP).any(axis=(1,3))
    tex=t[2::STEP,2::STEP];cost=(1+.35*(tex==2)+.85*(tex==12)+1.4*(tex==13)+.6*(tex==3)+.65*(1+np.sin(xx/13+np.sin(yy/17))*np.cos(yy/21-xx/39)))
    rows=[];cols=[];values=[];portals={}
    def edge(a,b,weight):
        rows.extend([a,b]);cols.extend([b,a]);values.extend([weight,weight])
    for dx,dy in [(1,0),(0,1),(1,1),(-1,1)]:
        ny=yy+dy;nx=xx+dx;inside=(nx>=0)&(nx<sx)&(ny<sy);cy=ny.clip(0,sy-1);cx=nx.clip(0,sx-1);mask=inside&land&land[cy,cx]
        if dx and dy:mask&=land[yy,cx]&land[cy,xx]
        edge(nodes[mask],nodes[cy[mask],cx[mask]],((cost[mask]+cost[cy[mask],cx[mask]])*.5*np.hypot(dx,dy)).astype('f'))
    for gy in range(7,sy-5,5):
        y=gy*4+2;wet=t[y]==4;starts=np.flatnonzero(wet&~np.roll(wet,1));ends=np.flatnonzero(wet&~np.roll(wet,-1))
        for l,r in zip(starts,ends):
            if not 3<=r-l+1<=17 or l<16 or r>w-20 or (250<l<335 and 225<y<310):continue
            if not all(np.all(t[y-1:y+2, x]!=4) for x in (l-2,r+2)):continue
            a=(l-3)//4;b=(r+3)//4
            while a>=0 and not land[gy,a] and a*4>l-23:a-=1
            while b<sx and not land[gy,b] and b*4<r+23:b+=1
            if a<0 or b>=sx or not(land[gy,a] and land[gy,b]):continue
            line=t[y,a*4+2:b*4+3]
            if np.isin(line,[8,9,16]).any() or (line==4).sum()!=r-l+1:continue
            n,m=int(nodes[gy,a]),int(nodes[gy,b]);edge(np.array([n]),np.array([m]),np.array([(b-a)*1.35+6]))
            portals[n,m]=portals[m,n]=(int(l),int(r),int(y))
    graph=coo_matrix((np.concatenate(values),(np.concatenate(rows),np.concatenate(cols))),shape=(sy*sx,sy*sx)).tocsr()
    nearest=distance_transform_edt(~land,return_distances=False,return_indices=True)
    def node(p):
        gy,gx=nearest[:,p['y']//4,p['x']//4];return int(nodes[gy,gx])
    def point(n):return (int(n%sx)*4+2,int(n//sx)*4+2)
    links=set()
    # Provincial roads reach the adjoining market first. Long trunk routes form loops and forks.
    for r in range(9):
        base=r*5
        for a,b in [(0,1),(0,3),(1,2),(3,4),(0,2 if r%2 else 4)]:links.add((base+a,base+b,False))
        if r%3<2:links.add((base+2,base+6,True))
        if r<6:links.add((base+4,base+16,True))
    drawn=Image.new('L',(w,h));pen=ImageDraw.Draw(drawn);decks={};routes=[]
    from itertools import groupby
    for start,g in groupby(sorted(links),key=lambda e:e[0]):
        origin=node(places[start]);distance,pred=dijkstra(graph,indices=origin,return_predecessors=True)
        for a,b,major in g:
            finish=node(places[b]);assert np.isfinite(distance[finish]),(a,b)
            path=[finish]
            while path[-1]!=origin:path.append(int(pred[path[-1]]))
            path.reverse();coords=[(places[a]['x'],places[a]['y'])]+[point(n) for n in path]+[(places[b]['x'],places[b]['y'])]
            width=4 if major else 2
            pen.line(coords,fill=1,width=width,joint='curve')
            for left,right in zip(path,path[1:]):
                if (left,right) in portals:
                    span=portals[left,right];decks[span]=max(width,decks.get(span,0))
            routes.append(dict(a=a,b=b,kind='highway' if major else 'trade road',line=[list(q) for j,q in enumerate(coords) if j%4==0 or j==len(coords)-1]))
    mask=np.asarray(drawn)>0;t[mask&~blocked]=1
    bridges=[]
    for (l,r,y),wide in sorted(decks.items()):
        t[y-1:y+2,l-1:r+2]=np.where(t[y-1:y+2,l-1:r+2]==4,5,1)
        span=r-l+1;key='log-span' if span<=5 and wide<4 else 'timber-span' if span<8 else 'mason-span'
        if wide==4:key='shield-span' if span>=10 else 'mason-span'
        if 1150<l<1750 and y>1480:key='garden-span'
        bridges.append(dict(asset=key,x=(l+r+1)/2,y=y+.5,left=l,right=r+1,width=span+2.6,roadWidth=wide))
    return routes,bridges
