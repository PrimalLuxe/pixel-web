"""Spatially streamed scene catalog. Collision and sprite anchors use the same world coordinates."""
import math
import ecology
from feature_types import identity
from footprints import rectangles
from collections import defaultdict
from functools import lru_cache
from itertools import chain
CELLS=64
def mix(x,y,seed=0):
    n=(x*374761393+y*668265263+seed*2246822519)&0xffffffff
    n=((n^(n>>13))*1274126177)&0xffffffff
    return ((n^(n>>16))&0xffffffff)/4294967296
class Catalog:
    def __init__(self,world,terrain,provinces):
        self.removed=set();self.w=world['width'];self.h=world['height'];self.terrain=terrain;self.provinces=provinces
        self.village=world['places'][world['benchmark']]
        self.static=defaultdict(list);self.solids=defaultdict(list)
        self.parcels=defaultdict(list)
        for site in world.get('wildSites',[]):
            x,y=site['x'],site['y']
            for j in range((y-12)//64,(y+12)//64+1):
                for i in range((x-12)//64,(x+12)//64+1):self.parcels[i,j].append((x-10,y-9,x+10,y+8))
            for obj in site['objects']:self.add(dict(obj))
        for bridge in world.get('bridges',[]):
            self.add(dict(asset=bridge['asset'],x=bridge['x'],y=bridge['y']+bridge['width']*.16,width=bridge['width'],deck=True))
        for place in world['places']:
            # Protect the compact planted courtyards; allow wild stands between districts.
            for d in place.get('districts',[place]):
                rx,ry=(27,23) if place['id']==world['benchmark'] else (12,12)
                x,y=d['x'],d['y'];bounds=(x-rx,y-ry,x+rx,y+ry)
                for j in range(int(y-ry)//64,int(y+ry)//64+1):
                    for i in range(int(x-rx)//64,int(x+rx)//64+1):self.parcels[i,j].append(bounds)

            for obj in place['buildings']:
                x,y=obj['x'],obj['y']
                if 'asset' not in obj:
                    # Inherited settlement layout, including historical obstacle extents.
                    key={'keep':'fortgate','market':'produce','inn':'inn','wardrobe':'herbalist','tower':'tower','barn':'barn','house':['cottage','thatch','gable','manor'][(int(x+y)+place['realm'])%4],'smith':'smithy','mill':'dairy','council':'hall','hall':'hall'}[obj['kind']]
                    width=7 if obj['kind']=='keep' else 5
                    height=5 if obj['kind'] in ('keep','tower','mill') else 3
                    self.add(dict(asset=key,x=x+.5,y=y+1,width=width,foot=[width,height]))
                else:self.add(dict(obj))
            for obj in place.get('props',[]):self.add(dict(obj))
            for obj in place.get('actors',[]):self.add(dict(obj))
    def add(self,obj):
        x,y=obj['x'],obj['y']
        self.static[int(x)//CELLS,int(y)//CELLS].append(obj)
        for bounds in rectangles(obj):
            for iy in range(math.floor(bounds[1]),math.ceil(bounds[3])+1):
                for ix in range(math.floor(bounds[0]),math.ceil(bounds[2])+1):self.solids[ix,iy].append(bounds)
    def benchmark(self,x,y):return abs(x-self.village['x'])<=39 and abs(y-self.village['y'])<=33
    @lru_cache(128)
    def vegetation(self,cx,cy):
        return ecology.generate(self,cx,cy)
    def blocked(self,x,y):
        deck=self.village['crossing']
        if deck['channelLeft']<=x<deck['channelRight'] and abs(y-deck['y'])<2.5:
            if abs(y-deck['y'])>deck['halfLane']:return True
        if any(l<=x<r and t<=y<b for l,t,r,b in self.solids.get((int(x),int(y)),())):return True
        # Tiny spatial lookup avoids iterating through every tree on every movement substep.
        return any(l<=x<r and t<=y<b for l,t,r,b in self.nature_hits(int(x)//CELLS,int(y)//CELLS).get((int(x),int(y)),()))
    @lru_cache(48)
    def nature_hits(self,cx,cy):
        hits=defaultdict(list)
        for iy in range(cy-1,cy+2):
            for ix in range(cx-1,cx+2):
                for o in self.vegetation(ix,iy):
                    if 'foot' not in o or o.get('featureId') in self.removed:continue
                    w,d=o['foot'];bounds=(o['x']-w/2,o['y']-d,o['x']+w/2,o['y'])
                    for j in range(math.floor(bounds[1]),math.ceil(bounds[3])+1):
                        for i in range(math.floor(bounds[0]),math.ceil(bounds[2])+1):hits[i,j].append(bounds)
        return hits
    @lru_cache(128)
    def timber(self,cx,cy):
        return [(o['featureId'],o['x'],o['y']) for o in self.vegetation(cx,cy) if 'featureId' in o]
    def objects(self,cx,cy):
        out=[]
        for o in chain(self.static[cx,cy],self.vegetation(cx,cy)):
            if o.get('featureId') in self.removed:continue
            key=identity(o)
            out.append(dict(o,objectId=key) if key else o)
        return out
