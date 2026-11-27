"""Build local frontages along a distinct working street in each realm, retaining the surrounding wards."""
import math
from PIL import Image,ImageDraw
import numpy as np
# Each frontage is anchored by its own street, public workspace, skyline and front garden.
STREETS=[
 ('Press lane',[(-13,4),(-7,2),(-2,2),(3,0),(7,1),(13,4)],[('dairy',-6,-1,6.8),('thatch',2,-3,5.7),('inn',10,.4,6.4),('cheese',5,6.5,3.6),('barn',-10,8,6.5)],'orchard','haycart','wattle'),
 ('The eel market',[(-12,5),(-7,3),(-3,0),(3,.5),(7,-3),(12,-4)],[('store',-9,.8,6),('pg-cottage',-3,-2.8,4.7),('inn',4,-3.6,6.7),('fishcart',5,5.2,4.6),('gable',-6,8.8,5.9)],'willow','cask','reeds'),
 ('Pilots’ road',[(-13,-1),(-8,1),(-3,1),(2,0),(6,-2),(13,-2)],[('pg-inn',-6,-1.7,6.3),('pg-fishmarket',3,-2.2,4.8),('store',10,-4.2,6.3),('pg-cottage',7,5.9,4.8),('pg-cottage',-8,7.5,5.3)],'pg-pine','pg-crate','wattle'),
 ('The sawyers’ bend',[(-11,-6),(-7,-3),(-5,1),(0,2),(6,1),(12,4)],[('foresterhouse',-7,-4.4,6.6),('pg-cottage',.3,-2.8,4.8),('shed',8,-1.3,5.1),('stable',-10,6.2,6.3),('thatch',4,8.2,6)],'oak','log','hedge'),
 ('Threshers’ row',[(-14,-2),(-8,-2),(-3,0),(1,1),(6,.7),(12,0)],[('barn',-7.8,-3.2,7.5),('dairy',1.1,-2.6,6.5),('store',9.6,-3.4,5.4),('produce',5.2,5.9,4.15),('thatch',-6.4,7.8,5.3)],'linden','haycart','wattle'),
 ('Masons’ stair',[(-13,5),(-8,5),(-5,1),(0,0),(5,0),(8,-2),(13,-3)],[('tower',-10,1.4,4.5),('smithy',-4,-2.1,6.4),('hall',4.5,-2.2,6.6),('store',7.8,5.6,5),('gable',-5.9,9,6.1)],'fir','quarryspur','boulder'),
 ('The furnace lane',[(-14,2),(-7,2),(-2,.8),(4,-1),(8,-1),(12,-3)],[('pg-foundry',-7,-.9,7.7),('longhouse',2.5,-4.2,6),('pg-forge',9,-2.7,5.1),('outpost',-8,7.5,6.2),('store',4.8,7.1,5.8)],'copper','pg-cart','pg-ore'),
 ('The linden garden',[(-13,0),(-8,-.7),(-4,1),(0,1.8),(4,1),(8,2),(11,5)],[('herbalist',-7,-2.2,5.6),('manor',1.3,-2.1,6.7),('foresterhouse',9.6,0,5.8),('cloth',4.6,7.6,3.8),('cottage',-5.1,8,5.5)],'blossom','well','lavender'),
 ('The carriers’ yard',[(-12,-3),(-7,-.8),(-2,1),(2,1),(7,-1),(12,-.8)],[('longhouse',-8,-3.5,6.6),('store',.8,-2.5,5.8),('fishcart',8,-2.6,4.2),('inn',-7.6,6.1,6.8),('shed',7.8,7,5.1)],'birch','cask','reeds')]
def compose(t,world):
    for place in world['places'][:45]:
        if place['kind']=='capital' or place['id']==world['benchmark']:continue
        r=place['realm'];label,road,fronts,tree,working,edge=STREETS[r]
        x,y=place['x'],place['y'];size=place['kind'];variant=place['id']%5
        mirror=-1 if variant in (2,3) else 1;spread=1.09 if size=='city' else .96 if variant==3 else 1
        def xy(a,b):return round(x+mirror*a*spread,2),round(y+b,2)
        for k in ('buildings','props','actors'):
            place[k]=[o for o in place[k] if abs(o['x']-x)>14 or abs(o['y']-y)>12]
        place['districts'][0]['name']=label
        box=t[y-13:y+14,x-16:x+17];old=box.copy();grid=old.copy()
        # The meeting green narrows into a material-appropriate street. Keep through roads at its edge.
        grid[np.isin(grid,[1,14,17,18,19])]=0
        im=Image.fromarray(grid);ink=ImageDraw.Draw(im)
        def local(a,b):
            vx,vy=xy(a,b);return round(vx-x+16),round(vy-y+13)
        points=[local(a,b) for a,b in road];surface=14 if size=='city' or r in (2,5,6) else 17
        ink.line(points,fill=surface,width=3 if size!='village' else 2,joint='curve');ink.line([local(0,0),min(points,key=lambda q:math.dist(q,(16,13)))],fill=surface,width=2)
        for j in range(27):
            for i in range(33):
                if j not in (0,26) and i not in (0,32):continue
                if old[j,i] not in (1,14,17,18,19):continue
                target=min(points,key=lambda q:math.dist((i,j),q));ink.line([(i,j),target],fill=17,width=2)
        def sprite(k,a,b,wide,group='props',foot=None):
            vx,vy=xy(a,b)
            if t[int(vy),int(vx)] in (4,5,8,9,16,22,23):return
            o=dict(asset=k,x=vx,y=vy,width=wide)
            if foot:o['foot']=foot
            place[group].append(o)
        for n,(k,a,b,wide) in enumerate(fronts):
            # The village workshop is distinct from the corresponding urban institution.
            if size=='village' and n==2 and r not in (2,6):k=['cottage','gable','pg-cottage','thatch','barn','smithy','pg-forge','herbalist','shed'][r]
            if variant==3 and n==1:a+=1;b-=.6
            sprite(k,a,b,wide,'buildings',[round(wide*.73,2),round(wide*.19,2)])
            door=local(a,b+1);near=min(points,key=lambda q:math.dist(q,door));ink.line([door,near],fill=18,width=1)
            if n in (0,2,4):
                sprite(edge,a+wide*.43,b+.4,1.5 if edge in ('wattle','hedge') else .96)
                sprite('whiteflower' if r in (0,3,7) else 'tuft',a-wide*.4,b+.3,.7)
        if size=='city':sprite('manor' if r!=2 else 'pg-quaygate',-1.2,-7.6,7.8,'buildings',[5.1,1.4])
        else:
            field=[local(6,7),local(12,12)];l,u=map(min,zip(*field));rr,bb=map(max,zip(*field))
            if r in (0,3,4,7):ink.rectangle((l,u,rr,bb),fill=20 if variant==1 else 21)
        fresh=np.asarray(im);dry=~np.isin(old,[4,5,8,9,16,22,23]);box[dry]=fresh[dry]
        sprite(tree,-11.8,-2.3,4.5);sprite(tree,11.4,7.8,5.1);sprite(tree,-10.4,11.4,5.6)
        sprite(working,-4.8,4.5,2.4 if working not in ('cask','pg-crate') else 1.05)
        if working in ('pg-crate','cask'):
            sprite(working,-5.7,4.8,.92);sprite('crate',-4.9,5.45,.75)
        elif r in (3,5,6):sprite(working,-6.4,4.9,1.7)
        for j,(a,b) in enumerate([(-4.2,2.2),(2.7,.9),(6,3.6)]):
            vx,vy=xy(a,b);place['actors'].append(dict(asset=['merchant','gatherer','walker'][j],x=vx,y=vy,height=1.2,travel=1.6+j*.33,action='walk'))
