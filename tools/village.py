"""Authored benchmark on the existing Alder Vale site. Coordinates are in canonical world tiles."""
from PIL import Image, ImageDraw
import numpy as np
def compose(terrain,meta):
    place=meta['places'][meta['benchmark']];cx,cy=place['x'],place['y']
    ox,oy=cx-42,cy-36
    a=terrain[oy:oy+74,ox:ox+86].copy();water=np.isin(a,[4,5])
    # Preserve the inherited arterial road at the edge, regrade the actual settlement parcel.
    a[8:62,12:65]=0;a[water]=4
    im=Image.fromarray(a);d=ImageDraw.Draw(im)
    def points(coords):return [(round(cx+x-ox),round(cy+y-oy)) for x,y in coords]
    def lane(coords,material,width):d.line(points(coords),fill=material,width=width,joint='curve')
    lane([(-32,-1),(-21,1),(-12,3),(-6,2),(0,1),(7,1),(12,3),(17,3),(23,1),(40,-1)],1,3)
    lane([(-6,2),(-3,1),(2,1),(6,1)],14,3)
    lane([(-13,-22),(-12,-12),(-9,-6),(-6,2),(-8,11),(-12,18),(-19,28)],1,2)
    lane([(2,1),(4,6),(6,10),(9,17),(14,22)],1,2)
    lane([(-10,-10),(-5,-9),(0,-10),(6,-10),(9,-8)],1,2)
    lane([(8,-10),(8,-5),(6,1)],1,2)
    lane([(-8,10),(-3,9),(4,8),(10,8)],1,2)
    for rect in [[(-28,-16),(-22,-10)],[(-26,-7),(-20,-2)],[(21,-10),(28,-4)],[(20,11),(25,16)],[(-19,17),(-13,23)]]:
        d.rectangle(points(rect),fill=7)
    a=np.asarray(im).copy();cross=water&np.isin(a,[1,14]);a[water]=4;a[cross]=5
    terrain[oy:oy+a.shape[0],ox:ox+a.shape[1]]=a
    buildings=[];props=[];actors=[]
    def building(key,x,y,width,foot,kind='house'):
        buildings.append(dict(asset=key,x=cx+x,y=cy+y,width=width,foot=foot,kind=kind))
    def prop(key,x,y,width,foot=None):
        p=dict(asset=key,x=cx+x,y=cy+y,width=width)
        if foot:p['foot']=foot
        props.append(p)
    def actor(key,x,y,height,action='idle',travel=0):
        actors.append(dict(asset=key,x=cx+x,y=cy+y,height=height,action=action,travel=travel))
    building('inn',-4.2,-1.2,6.0,[4.6,1.7],'inn')
    building('manor',3,-3.2,5.3,[4.2,1.6])
    building('herbalist',9,-4.6,4.5,[3.4,1.2])
    building('thatch',-11.6,-4,4.8,[3.8,1.3])
    building('dairy',-18,-8.6,6.4,[4.8,1.5],'barn')
    building('stable',-17,6.4,5.8,[4.5,1.4],'barn')
    building('gable',-12,9.5,4.4,[3.2,1.4])
    building('produce',-4.4,6.2,3.6,[2.5,.7],'market')
    building('cheese',-.2,6.7,2.4,[1.6,.7],'market')
    building('cottage',5,13,4.6,[3.4,1.4])
    building('smithy',-5.5,16.5,5.5,[4.1,1.3],'smith')
    building('barn',22,-.8,5.9,[4.6,1.7],'barn')
    building('hall',-4,-11.5,4.6,[3.4,1.2],'council')
    building('longhouse',3.4,-12.5,5.2,[3.9,1.6]);building('shed',25,9,3.7,[2.6,.8])
    prop('well',2.35,3.2,1.85,[1.15,.6]);prop('banner',-1.3,-.8,.63);prop('banner',7.8,-6,.65)
    for x,y,s in [(-9,-2.2,3.8),(-14,-.4,3.9),(6.5,-1.7,2.7),(8.7,6.8,3.6),(-8.3,5.9,3.8),(-13.8,14,4.3),(1,10.7,3.3),(-1,-6,3.0)]:
        prop('linden' if x<0 else 'orchard',x,y,s,[.5,.34])
    for x,y,w,key in [(11,-.6,3.6,'willow'),(14,9,4.1,'willow'),(10.7,12.5,2.9,'birch'),(16,-8,3.5,'willow'),(18,5.7,3,'birch'),(-1.1,4.3,.55,'whiteflower'),(2.1,4.1,.5,'poppies'),(8.8,-3,.95,'lavender'),(-7.1,-.7,1,'hedge'),(3.9,-2.7,1.3,'berries'),(-3.8,-.6,.65,'whiteflower'),(-10,5.7,.8,'poppies'),(-5.6,7.3,.85,'berries'),(1.5,-1,.51,'whiteflower'),(10.6,4.6,.84,'reeds'),(10,7.1,.89,'reeds')]:prop(key,x,y,w)
    for x in [-25,-23.5,-22,-20.5,-19]:prop('fence',x,3.7,1.55,[1.3,.18])
    for x in [-19.2,-17.7,-16.2,-14.7]:prop('wattle',x,-3,1.5,[1.35,.18])
    for x in [-5.8,-4.4,-3,-1.6]:prop('wattle',x,-8,1.4)
    for x in [19,21,23,25]:prop('fence',x,11,2)
    for x,y in [(-12,-13),(-15,-16),(-10,-19),(-8,-15),(-4,-17),(0,-19),(7,-20),(10,-17),(20,15),(22,19),(-20,17)]:prop('orchard',x,y,3.35,[.5,.3])
    # Sheltered cider orchard and birches frame the green; the main lane stays clear.
    for x,y,tree,size in [(-14,-11,'oak',5.5),(-10,-14,'oak',5.4),(-6,-14,'copper',4.2),(11,-14,'linden',4.7),(15,-11,'birch',3.3),(-16,13,'oak',5.0),(13,15,'willow',5.0)]:
        prop(tree,x,y,size,[.65,.4])
    for x,y in [(-9,-1),(-8.4,-1.2),(-7.8,-1.1),(2,-2.8),(2.6,-2.6),(7.6,6.8),(8,7),(-11,9.7),(8,-4.5),(-3.6,-1.4)]:
        prop('whiteflower' if x<0 else 'lavender',x,y,.54)
    # West bank and bridge contact align with the simulated crossing at y+3.
    bridge_xs=np.where(a[cy+3-oy,:]==5)[0]
    if len(bridge_xs):
        ix=ox+float(np.mean(bridge_xs))+.5
        prop('footbridge',ix-cx,4.7,len(bridge_xs)+1.7)
        # The physical deck runs east-west; projected feet rise onto the painted arch.
        place['crossing']=dict(x=ix,y=cy+3.5,width=len(bridge_xs)+1.7,anchorY=cy+4.7,
            halfLane=.76,channelLeft=int(bridge_xs.min()+ox),channelRight=int(bridge_xs.max()+ox+1),
            profile=[[0,0],[.12,.36],[.28,.86],[.53,1.18],[.76,1.27],[.9,.68],[1,0]],
            foreground='footbridge-front')
    # Small paired tufts break up the greens along road shoulders and pasture gates.
    for x,y in [(-6.8,.5),(-8.6,1.5),(-1.5,3.3),(4.6,-.2),(6.1,2.2),(-10,4.1),(-5.5,7.1),(3.9,5.9),(9.6,1.6),(-13.5,2.9),(-1.6,-4.3),(.2,-7.5),(5.8,-7.9),(2.6,10.4),(-6,12.2),(-1.5,8.7),(7.2,10.5)]:
        prop('tuft',x,y,.54);prop('grassflowers',x+.47,y+.18,.42)
    for x,y in [(10.2,-4),(11.4,1.4),(10.0,7.6),(12,10),(16.1,1.6),(16.9,-4.9),(12.3,15.2)]:
        prop('rush',x,y,.92);prop('reeds',x+.45,y+.42,.72)
    actor('baker',-4.9,.0,1.17);actor('merchant',-3.2,6.65,1.2);actor('gatherer',7.15,-3.4,1.12)
    actor('walker',-1.0,2.15,1.18,'walk',2.4);actor('herder',-16,3.1,1.18)
    actor('peck',5.3,4.45,.5,'forage');actor('peck',6,4.9,.47,'forage')
    actor('sheep',-12.8,2.2,.8,'graze');actor('sheep',-14.0,1.3,.72,'graze')
    actor('dog',-5,3.5,.56,'walk',1.4);actor('cat',2.7,-2.75,.52)
    actor('traveler',19,1.5,1.23);actor('guard',-2.4,-10.8,1.22);actor('miller',23,1,1.25)
    # A tree's feet are always on land. Reed clumps can sit at the wet margin,
    # but the source clump includes earth and must not float in mid-channel.
    from math import floor,hypot
    trees={'oak','linden','orchard','maple','willow','birch','fir','pine','copper'}
    for obj in props:
        name=obj['asset']
        if name not in trees|{'rush','reeds'}:continue
        x,y=obj['x'],obj['y'];ix,iy=floor(x),floor(y)
        if terrain[iy,ix] in (4,5):
            sites=[(ix+dx+.5,iy+dy+.5) for dx in range(-7,8) for dy in range(-6,7)
                if terrain[iy+dy,ix+dx] in (0,2,6,11,12)]
            if sites:obj['x'],obj['y']=min(sites,key=lambda pt:hypot(pt[0]-x,pt[1]-y))
        if name in trees:obj.setdefault('foot',[.44,.30])
    place.update(buildings=buildings,props=props,actors=actors,extent=40,waterName='Candle Beck')
