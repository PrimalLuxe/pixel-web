"""Fit the actual ambient routes to the completed terrain and collision footprints."""
from itertools import chain
from math import ceil
from scenery import Catalog
def traversable(terrain,catalog,x,y):
    for dx,dy in [(-.22,-.22),(.22,-.22),(-.22,.22),(.22,.22)]:
        a,b=x+dx,y+dy
        if terrain[int(b),int(a)] in (4,8,9,16) or catalog.blocked(a,b):return False
    return True
def fit(terrain,province,world):
    catalog=Catalog(world,terrain.tobytes(),province.tobytes())
    repairs=0;tested=0
    for host in chain(world['places'],world['wildSites']):
        actors=host.get('actors') if 'actors' in host else [o for o in host['objects'] if 'height' in o]
        for actor in actors:
            x,y=actor['x'],actor['y'];travel=actor.get('travel',0);steps=max(1,ceil(travel/.14))
            def safe(a,b):return all(traversable(terrain,catalog,a+travel*i/steps,b) for i in range(steps+1))
            tested+=1
            if safe(x,y):continue
            offsets=sorted(((i*.5,j*.5) for i in range(-10,11) for j in range(-10,11)),key=lambda q:(q[0]*q[0]+q[1]*q[1],abs(q[1])))
            for dx,dy in offsets:
                if safe(x+dx,y+dy):
                    actor.update(x=round(x+dx,2),y=round(y+dy,2));repairs+=1;break
            else:raise ValueError('No passable route for '+host['name']+'/'+actor['asset'])
    world['actorAudit']={'actors':tested,'repositioned':repairs,'maxSampleSpacingTiles':.14}
