"""Bake closed, obstacle-checked NPC walks. A phase includes walking out, pausing and returning."""
import json,math
from pathlib import Path
from itertools import chain
HUMANS={'walker','merchant','gatherer','herder','guard','baker','miller','traveler'}
def bake(world,terrain,province):
    from scenery import Catalog
    cat=Catalog(world,terrain,province);width=world['width'];routes={}
    def safe(x,y):
        return all(terrain[int(y+b)*width+int(x+a)] not in (4,8,9,16,22,23,27) and not cat.blocked(x+a,y+b) for a,b in ((-.22,-.22),(.22,.22),(-.22,.22),(.22,-.22)))
    for site in chain(world['places'],world.get('wildSites',[])):
        for o in site.get('actors',site.get('objects',[])):
            if o['asset'] not in HUMANS:continue
            key=ident(o);seed=sum(map(ord,key));x,y=o['x'],o['y']
            offsets=sorted(((i*.5,j*.5) for i in range(-10,11) for j in range(-10,11)),key=lambda v:math.hypot(*v))
            for ox,oy in offsets:
                a,b=x+ox,y+oy
                if not safe(a,b):continue
                points=[[a,b]]
                for leg in range(2):
                    sx,sy=points[-1]
                    dirs=[(1,0),(0,1),(-1,0),(0,-1)];dirs=dirs[(seed+leg)%4:]+dirs[:(seed+leg)%4]
                    for dx,dy in dirs:
                        if leg and dx*(sx-a)+dy*(sy-b)<0:continue
                        length=min(3.8,max(.9,o.get('travel',0) or 1.8+(seed%4)*.35));n=0
                        for i in range(1,round(length*8)+1):
                            if not safe(sx+dx*i/8,sy+dy*i/8):break
                            n=i
                        if n>=6:points.append([sx+dx*n/8,sy+dy*n/8]);break
                    if len(points)==1:break
                if len(points)>1:routes[key]=points;break
            else:raise ValueError('No safe patrol '+key)
    return routes
def ident(o):return f"{o['asset']}:{o['x']}:{o['y']}"
if __name__=='__main__':
    import sys,zlib
    root=Path(__file__).resolve().parents[1];sys.path.insert(0,str(root))
    w=json.loads((root/'world.json').read_text());data=bake(w,*[zlib.decompress((root/p).read_bytes()) for p in ['terrain.bin','provinces.bin']])
    (root/'patrols.json').write_text(json.dumps(data,separators=(',',':')));print(len(data),'validated patrols')
