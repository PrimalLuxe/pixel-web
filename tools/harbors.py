"""Coastal shipwright yard, fishing berths and traversable planked surfaces."""
import math
def finish(t,w,house,put,actor,street):
    cap=w['places'][10];islands=w['places'][58:61]
    def nearest(x,y,codes,r=18):
        a,b=round(x),round(y)
        return min(((i,j) for i in range(a-r,a+r+1) for j in range(b-r,b+r+1) if t[j,i] in codes),key=lambda q:math.dist(q,(x,y)))
    yard=next(lm for lm in w['landmarks'] if lm['name']=='The Slipways');x,y=yard['x'],yard['y']
    cap['props']=[o for o in cap['props'] if math.dist((o['x'],o['y']),(x,y))>7]
    cap['districts'].append(dict(name=yard['name'],x=x,y=y))
    land=(0,1,2,3,6,10,11,12,13,14,17,18,19,24)
    for key,dx,dy,sz in [('store',-9,-2,6.3),('pg-cottage',-3,-4,4.8),('shed',-8,6,5.2)]:
        a,b=nearest(x+dx,y+dy,land);house(cap,key,a+.3,b+.7,sz)
    street([(x-11,y+2),(x-6,y),(x-2,y+1),(x,y)],17,2)
    for key,dx,dy,size in [('pg-pit-boards',-3.4,2.8,2.45),('pg-pit-boards',-3.6,3.65,2.22),('pg-beam',-1.1,-1.2,2.85),('pg-rope',2.9,2.1,1.35),('pg-fishcrate',-4.4,-.4,1.2),('pg-anchor',1.4,2.3,1.1),('pg-cavebench',-5,4,2.6),('pg-windtree',-12,1,5.4),('pg-seagrass',1.3,4.5,.85)]:
        a,b=x+dx,y+dy
        if key in ('pg-anchor','pg-rope','pg-seagrass'):
            a,b=nearest(a-2,b,(24,0,17));a+=.32 if key=='pg-rope' else -.24;b+=.35
        put(cap,key,a,b,size)
    actor(cap,x-2.5,y+.5)
    a,b=nearest(x+5,y+2,(23,));pier=(a+.5,b+1.5);put(cap,'pg-pier',*pier,4.4)
    a,b=nearest(x+8,y-1,(22,));trader=(a+.5,b+.5);put(cap,'pg-trader',*trader,5.4)
    berths=[(i+.5,j+.5) for i in range(x-9,x+15) for j in range(y-9,y+15)
            if t[j,i] in (22,23) and math.dist((i+.5,j+.5),pier)>4.3 and math.dist((i+.5,j+.5),trader)>4.5]
    berth=min(berths,key=lambda pt:math.dist(pt,(pier[0]+3,pier[1]+3)));put(cap,'pg-skiff',*berth,3.1)
    for n,site in enumerate(islands):
        x,y=site['x'],site['y']
        if n==1:
            site['buildings']=[o for o in site['buildings'] if o['asset']!='pg-fishmarket']
            house(site,'watch',x-4.3,y+4.4,3.8)
        else:
            put(site,'pg-net',x-3.2,y+4.7,1.8);put(site,'pg-fishcrate',x-2.2,y+4.9,1)
        for key,dx,dy,size in [('pg-windtree',-5,-1.3,4.5),('pg-seagrass',4.4,3.5,1.2),('pg-rope',3.1,1.9,1.2)]:
            put(site,key,x+dx,y+dy,size)
    w['piers']=[]
    for site in w['places']:
        for obj in site['props']:
            if obj['asset']!='pg-pier':continue
            obj['deck']=True;size=obj['width'];ox,oy=obj['x'],obj['y']
            stamped=[]
            for j in range(math.floor(oy-size),math.ceil(oy)+1):
                for i in range(math.floor(ox-size/2),math.ceil(ox+size/2)+1):
                    u=(i+.5-ox)/size;v=(j+.5-oy)/size
                    if abs(u)<.14 and -.90<v<-.11 or abs(u)<.40 and -.86<v<-.60:
                        if t[j,i] in (22,23,24):t[j,i]=26
                        stamped.append([i,j])
            w['piers'].append(dict(x=ox,y=oy,tiles=stamped,site=site['id']))
