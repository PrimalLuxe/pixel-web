"""Hand-built arrival precincts. Each uses its own street section, frontage and foreground."""
import math,random
import numpy as np
from PIL import Image,ImageDraw
from tools.basins import curve
from tools.districts import SIZE
# Object positions mark the foot of each facade. Routes and alleys are authored together.
PLAZAS=[
 ('Press Green',[(-18,3),(-9,2),(-2,1),(5,3),(18,0)], [('dairy',-6,-1,6.4),('hall',2,-3,5.8),('inn',10,-1,5.4),('cheese',-4,5.9,2.8),('produce',.2,7.2,3.7),('thatch',-12,7,5.2),('well',4.4,4.4,1.6)],'orchard'),
 ('Reedwater Quay',[(-16,7),(-8,5),(-1,1),(7,0),(14,-4)],[('store',-8,-2,4.4),('fishcart',-2.9,-2.1,4.5),('inn',4.5,-3.4,6.9),('store',10,-6,4.5),('cloth',-9,8,3.7),('gable',3.5,8.3,5.4),('shed',9.4,6.6,4)],'willow'),
 ('Drovers’ Gate',[(-18,4),(-9,3),(-1,1),(3,-3),(11,-5)], [('watch',-5,-2,4),('gatehouse',1.8,-4.4,6.8),('stable',9,1,6.8),('longhouse',-10,1,6.1),('outpost',-4,8.2,6.1),('well',4.3,3.3,1.8),('tower',8.7,8.7,4.3)],'pine'),
 ('Coppice Lane',[(-16,-4),(-10,-2),(-3,2),(4,.7),(16,4)],[('foresterhouse',-7,-2,6.7),('shed',-.7,-3.8,4),('thatch',6,-2.5,5.9),('stable',-8,8.2,6),('inn',7.1,8.3,6.5),('produce',1,5.4,3.8)],'oak'),
 ('The Corn Exchange',[(-17,1),(-11,2),(-3,.5),(5,1),(17,-1)],[('barn',-6,-2,7),('dairy',2.4,-3,7.5),('barn',11,-3.8,6.1),('produce',-5.6,5.6,4.25),('cloth',-.9,7,3.35),('produce',4.3,6.3,3.7),('store',10.5,5.8,4.6)],'linden'),
 ('Quarry Steps',[(-15,6),(-7,4),(0,1),(4,-2),(13,-3)],[('smithy',-6,-1.5,6.8),('hall',1,-4.8,5.9),('tower',6.3,-6.2,3.7),('gatehouse',12.2,0,7),('store',-7,8,4.1),('inn',3,8,6.6),('boulder',7.5,3.8,2.5)],'fir'),
 ('Banner Court',[(-17,3),(-8,2),(0,1),(9,1),(16,-2)],[('barbican',0,-3.3,8.8),('tower',-7,-2.7,4.4),('tower',6.9,-3.4,4.3),('outpost',-9,7.4,6.5),('stable',8,8.4,6.9),('banner',-3,0,1),('banner',3,-.5,1)],'copper'),
 ('Linden Walk',[(-16,3),(-9,4),(-3,2),(2,0),(8,-1),(17,1)],[('foresterhouse',-6,-1,5.9),('manor',1.4,-3.6,6.4),('cloth',7.7,-2.3,3.6),('herbalist',12.8,-1.5,5.6),('well',-2.8,5.2,2.1),('cottage',-9,9,5.2),('produce',5.4,6.6,4)],'blossom'),
 ('The Boat Yard',[(-16,-2),(-10,-1),(-4,1),(3,3),(10,2),(17,-2)],[('fishcart',-7,-3.4,4.6),('longhouse',-.7,-2.3,6.7),('store',6.5,-.6,4.1),('shed',11.3,-3.5,4.8),('inn',-8.7,7.5,6.7),('stable',4.2,9,6.5)],'birch')]
def author(t,world):
    for p in world['places']:
        typ=p['kind'];r=p['realm'];cx=p['x'];cy=p['y']
        if typ!='capital':continue
        title,main,layout,tree=PLAZAS[r];p['districts'][0]['name']=title
        def central(o):return abs(o['x']-cx)<15.2 and -12<o['y']-cy<11.6
        for k in ['buildings','props','actors']:p[k]=[o for o in p[k] if not central(o)]
        extent=18;sl=np.s_[cy-extent:cy+extent+1,cx-extent:cx+extent+1];base=t[sl].copy()
        mask=np.isin(base,[1,14,17,18,19]);land=base.copy()
        land[np.isin(land,[2,3,6,11,12,13,14,17,18,19,7,20,21])]=0
        land[mask]=0
        im=Image.fromarray(land);dr=ImageDraw.Draw(im)
        def path(pts,surface,width):
            dr.line(curve([(a+extent,b+extent) for a,b in pts]),fill=surface,width=width,joint='curve')
        path(main,19 if r in (2,5,6) else 17,3)
        for ys,xs in zip(*np.where(mask)):
            if ys not in (0,36) and xs not in (0,36):continue
            x,y=xs-extent,ys-extent
            ex,ey=min(main,key=lambda q:(q[0]-x)**2+(q[1]-y)**2)
            path([(x,y),((ex+x)/2+.5,(ey+y)/2-.5),(ex,ey)],17,2)
        # A small side alley winds through the working yards.
        path([(-12,10),(-8,6),(-4,4),(0,1)],18,1);path([(5,3),(6,7),(12,10),(18,9)],18,1)
        if r in (2,5,6):path([(-5,1),(-2,1),(3,.5)],14,3)
        if r==6:path([(0,-18),(0,-9),(0,-3),(0,1)],14,2)
        surface=np.array(im)
        if r in (1,8):
            # Sheltered millpond and inlets beside the market; their shore and piers are playable geometry.
            bank=[(-18,-18),(-6,-18),(-6,-13),(-9,-10),(-11,-5),(-13,-2),(-16,1),(-18,1)] if r==1 else [(10,-18),(18,-18),(18,0),(14,-1),(11,-4),(9,-9),(8,-14)]
            water=Image.new('1',im.size);ImageDraw.Draw(water).polygon([(a+18,b+18) for a,b in bank],fill=1)
            from scipy.ndimage import binary_dilation
            wet=np.array(water,bool);surface[binary_dilation(wet)&~wet]=10;surface[wet]=4
            ax,ay=(-11.1,-5.6) if r==1 else (11.5,-6.0)
            p['props'].append(dict(asset='lake-pier',x=cx+ax,y=cy+ay,width=4.6))
        t[sl]=surface
        def at(key,x,y,w,solid=True,category='props'):
            o=dict(asset=key,x=round(cx+x,2),y=round(cy+y,2),width=w)
            if solid:o['foot']=[round(w*.75,2),round(min(1.6,w*.25),2)]
            p[category].append(o)
        for key,x,y,w in layout:
            if key not in ('banner','well','boulder'):
                # Floors underneath buildings take their courtyard material. Keep the central travel lane open.
                at(key,x,y,w,True,'buildings')
            else:at(key,x,y,w,key!='banner')
        for x,y,w in [(-12,-2.3,4.7),(-10.2,3.3,3.5),(10.8,3.55,3.6),(12,9.4,5.2),(-13.6,8.8,5),(-4.8,-7.9,4),(5,-9.2,4.2)]:
            if t[round(cy+y),round(cx+x)] in (4,5):continue
            o=dict(asset=tree,x=cx+x,y=cy+y,width=w,foot=[.53,.35]);p['props'].append(o)
        for j,(key,x,y,w) in enumerate(layout):
            if key in ('banner','well','boulder'):continue
            for n in range(3):
                dx=x-w*.35+n*.45;dy=y+.14+(n%2)*.14
                at(['berries','poppies','whiteflower'][n],dx,dy,.62+n*.09,False)
            if r in (0,3,7):
                for n in range(2):at('wattle',x+w*.5+.7+n*1.3,y+.25,1.3,False)
        # Unload grain where the cart can turn, stack casks below the eaves and shade the foresters' yard.
        yards=[
          [('haycart',-7.7,3.4,2.65),('cask',-4.4,-.5,.9),('crate',-2.9,5.4,.8),('crate',-2.3,5.65,.65)],
          [('cask',-7.2,-.9,1),('cask',-6.25,-.75,.9),('crate',-4.95,-.45,.91),('crate',-3.9,-.65,.82),('haycart',8,2.7,2.8)],
          [('haycart',6.1,2.5,2.85),('crate',8.7,1.6,.86),('cask',-9.6,1.7,.96),('banner',1.5,-2.65,.85)],
          [('log',-3.8,-.65,2.1),('log',-3.4,.15,1.9),('haycart',7.7,5.2,2.8),('copse',-12.8,7.2,5.7)],
          [('haycart',-6.9,2.5,3.1),('haycart',7.7,2.9,2.7),('crate',-3.7,4.7,.87),('crate',-2.8,4.9,.8),('cask',1.9,-2.2,1)],
          [('crate',-5.4,-.5,1),('crate',-4.4,-.8,.86),('cask',-6.7,-.65,.91),('haycart',5.7,4.8,2.75)],
          [('cask',-5.5,-1.6,.85),('cask',-6.4,-1.45,.95),('haycart',8.2,4.5,2.6),('crate',4.9,-2.2,.86)],
          [('crate',5.5,-1.25,.84),('cask',-4.3,-.24,.78),('haycart',-9,3.7,2.6),('berries',-.7,-2.7,.94)],
          [('cask',5.8,.25,1),('cask',6.8,.1,.96),('crate',8.1,.28,.84),('crate',7.8,.75,.79),('haycart',-8.9,2.35,2.5)]]
        for item in yards[r]:at(*item)
        # Lay a short threshold path from each door to its front street.
        for key,x,y,w in layout:
            if key in ('banner','well','boulder'):continue
            ix,iy=round(cx+x),round(cy+y)
            for step in range(1,4):
                if t[iy+step,ix] in (0,2,3,11,12,13):t[iy+step,ix]=18
        if r==5:
            for j in range(5):at('outcrop',-12+j*1.7,-7.5-j%2,2.6,True)
        if r==6:
            for side in (-1,1):
                for k in range(3):at('wall',side*(8.9+k*2.25),-3.5,2.3)
        for a,x,y,h,m,dist in [('walker',-2.3,1.55,1.22,'walk',2.4),('merchant',-5.3,3.6,1.17,'idle',0),('dog',2.1,2.3,.56,'walk',1.4),('guard' if r in (2,5,6) else 'baker',4.3,-1.2,1.2,'idle',0),('gatherer',-6.2,-.7,1.15,'idle',0)]:
            p['actors'].append(dict(asset=a,x=cx+x,y=cy+y,height=h,action=m,travel=dist))
