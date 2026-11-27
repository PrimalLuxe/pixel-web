"""Settlement parcels authored around courtyards, working yards and the actual roads."""
import math,random
import numpy as np
from PIL import Image,ImageDraw
from scipy.ndimage import binary_dilation
from tools.basins import curve
# Each plan defines its central institution, building vernacular, working yards, planted trees
# and a unique series of district centres measured from the established coach stop.
PLANS=[
 ('Orchard hall','hall','dairy','cheese','thatch','orchard',[(-19,-13),(20,-5),(14,19),(-8,30),(-32,10),(16,-29)]),
 ('Fish exchange','fishcart','store','cloth','gable','willow',[(-24,4),(-42,18),(16,10),(32,27),(21,-16),(-6,-28)]),
 ('Drovers’ court','tower','stable','cheese','longhouse','pine',[(-10,-17),(-25,-28),(16,-5),(28,-20),(15,16),(-23,8)]),
 ('Foresters’ green','longhouse','shed','produce','thatch','oak',[(-23,-4),(-42,-13),(-19,16),(4,27),(24,10),(22,-12)]),
 ('Granary square','barn','dairy','produce','manor','linden',[(23,2),(38,-10),(11,19),(23,33),(-14,16),(-26,-9)]),
 ('Masons’ close','gatehouse','smithy','store','gable','fir',[(-16,10),(-31,23),(-20,-12),(3,-21),(23,-17),(22,5)]),
 ('Wardens’ bailey','fortgate','outpost','smithy','longhouse','copper',[(14,-17),(26,-29),(25,3),(13,21),(-15,17),(-21,-7)]),
 ('Garden court','herbalist','manor','cloth','gable','blossom',[(-15,-15),(7,-27),(21,-11),(28,6),(9,23),(-18,16)]),
 ('Pilots’ yard','fishcart','inn','store','cottage','birch',[(-21,8),(-33,22),(3,20),(18,29),(19,-3),(-9,-18)])]
SIZE={'fortgate':8.3,'tower':3.2,'gatehouse':6.4,'beacon':2.4,'watch':3.6,'hall':5.2,'inn':6.0,'stable':6.3,'dairy':5.9,'barn':6.1,'outpost':5.5,'smithy':5.7,'manor':5.4,'longhouse':5.5,'store':3.2,'shed':3.45,'cloth':3.4,'cheese':2.55,'fishcart':3.7,'produce':3.7}
def furnish(t,world):
    height,width=t.shape
    occupied=np.zeros(t.shape,bool)
    for p in world['places']:
        if p['id']!=world['benchmark']:continue
        occupied[p['y']-28:p['y']+28,p['x']-35:p['x']+35]=True
    for p in world['places']:
        if p['id']==world['benchmark']:continue
        realm=p['realm'];typ=p['kind'];cx,cy=p['x'],p['y'];rng=random.Random(6237+p['id'])
        title,civic,trade,stall,home,tree,wards=PLANS[realm]
        radius={'capital':61,'city':39,'town':32,'village':27,'border fort':23,'ferry landing':14}[typ]
        p.update(buildings=[],props=[],actors=[],districts=[],extent=radius)
        sl=np.s_[cy-radius:cy+radius+1,cx-radius:cx+radius+1]
        land=t[sl];used=occupied[sl];original=land.copy();im=Image.fromarray(land.copy());pen=ImageDraw.Draw(im);off=radius
        water=np.isin(land,[4,5,8,9,16]); lane_mask=np.zeros(land.shape,bool)
        def local(coords):return [(round(x+off),round(y+off)) for x,y in coords]
        def street(coords,material=17,breadth=2):
            pts=curve(local(coords));pen.line(pts,fill=material,width=breadth,joint='curve')
        def flush():
            a=np.array(im);valid=~water&~used;land[valid]=a[valid];lane_mask[:]=np.isin(land,[1,5,14,17,18,19])
        if typ=='ferry landing':
            shore=1 if 'West' in p['name'] else -1
            p['props'].append(dict(asset='lake-pier',x=cx+shore*3.5,y=cy+2,width=5.3))
            ward=[(0,0)];street([(-shore*7,-1),(0,0)],17,2)
        else:
            n={'capital':6,'city':3,'town':2,'village':1,'border fort':1}[typ]
            ward=[(0,0)]+[(int(x*(.75 if typ in ('town','village','border fort') else 1)),int(y*(.75 if typ in ('town','village','border fort') else 1))) for x,y in wards[:n]]
            if typ=='capital':
                ring=[(x*.92,y*.92) for x,y in sorted(ward[1:],key=lambda q:math.atan2(q[1],q[0]))];street(ring+[ring[0]],19,2)
            for j,(x,y) in enumerate(ward[1:]):
                a,b=min(ward[:j+1],key=lambda q:math.hypot(q[0]-x,q[1]-y))
                street([(a,b),((2*a+x)/3,(2*b+y)/3+2),((a+2*x)/3,(b+2*y)/3-1),(x,y)],19 if typ in ('capital','city') else 17,2)
        for j,(x,y) in enumerate(ward):
            pen.polygon(local([(x-5,y),(x-3,y-2),(x+4,y-2),(x+6,y+.6),(x+3,y+2),(x-4,y+2)]),fill=14 if typ in ('city','capital','border fort') else 17)
            street([(x-10,y+1),(x-3,y+.5),(x+4,y+.6),(x+11,y-1)],19 if typ=='capital' else 17,2)
        flush()
        if typ=='ferry landing':land[off,off]=1
        def add(key,x,y,main=True,scale=None):
            width=scale or SIZE.get(key,4.65);depth=min(1.8,max(.55,width*.26))
            for dx,dy in [(0,0),(-.7,-.6),(.8,.7),(-1.6,-1.3),(1.4,-1.5),(-1.4,1.4),(2,1.8)]:
                a,b=x+dx+off,y+dy+off
                if abs(a-off)<2.8 and abs(b-off)<2.2:continue
                l,r=math.floor(a-width*.44),math.ceil(a+width*.44);u,v=math.floor(b-depth),math.floor(b)+1
                if l<1 or r>=land.shape[1]-1 or u<1 or v>=land.shape[0]-1:continue
                box=np.s_[u:v,l:r]
                if (used[box]|water[box]|lane_mask[box]).any():continue
                obj=dict(asset=key,x=round(cx+a-off,2),y=round(cy+b-off,2),width=width,foot=[round(width*.78,2),depth],kind='structure')
                p['buildings' if main else 'props'].append(obj);used[box]=True
                return obj
        def prop(key,x,y,size,solid=False):
            a,b=round(x+off),round(y+off)
            if not(1<=a<2*off and 1<=b<2*off) or used[b,a] or water[b,a] or lane_mask[b,a] or math.hypot(x,y)<2.2:return
            obj=dict(asset=key,x=round(cx+x,2),y=round(cy+y,2),width=round(size,2));p['props'].append(obj)
            if solid:obj['foot']=[round(min(.75,size*.2),2),.32];used[b,a]=True
        def resident(key,x,y,h,action='idle',travel=0):
            iy,ix=round(y+off),round(x+off)
            if not (0<=iy<2*off and 0<=ix<2*off) or used[iy,ix] or water[iy,ix]:return
            p['actors'].append(dict(asset=key,x=round(cx+x,2),y=round(cy+y,2),height=h,action=action,travel=travel))
        for j,(x,y) in enumerate(ward):
            anchor=civic if j==0 else [trade,home,'inn',stall,'hall','stable'][j-1]
            if typ=='border fort':anchor='fortgate' if j==0 else 'watch'
            if typ=='ferry landing':anchor='store'
            if typ=='village' and not j:anchor=trade
            p['districts'].append(dict(name=title if j==0 else ['Working yard','Lower close','Inn green','Market lane','Upper court','Outer yards'][j-1],x=cx+x,y=cy+y))
            fallback=[(x-2,y-3),(x+2,y-4),(x-4,y-6),(x+4,y+6),(x-6,y+7),(x+7,y-7)]
            for ax,ay in fallback:
                if add(anchor,ax,ay):break
            frontages={
                'village':[(-5.4,-3.2),(4.5,-2.1),(-10,.5),(8.3,5.1),(-2,8.3),(4,9.5),(-6.1,-10.3),(6.8,-11)],
                'town':[(-5.7,-2.8),(3.9,-3.9),(-4.4,4.1),(1.2,5.3),(7.9,6.4),(-10.8,3.2),(-7,-9.5),(5.3,-10.8)],
                'city':[(-7,-3.8),(4.7,-3.5),(-5.6,4.2),(.4,5.1),(7.4,5.4),(-10.1,10),(-4,-9.6),(5,-10.1)],
                'border fort':[(-6.4,-3.2),(6.1,-3.3),(9,4.6),(-8,5.7),(-2,7.4),(5,8.8),(-3,-11.3),(7,-11.5)]}
            frontage=frontages.get(typ,[(-8,-4),(6,-3.8),(11,4.6),(-9,5.7),(-2,7.4),(5,8.8),(-3,-11.3),(7,-11.5)])
            for k,(ax,ay) in enumerate(frontage):
                ax*=(-1 if (p['id']+j)%3==1 else 1)
                key=([home,trade,stall,'shed',home,'herbalist','longhouse','cottage'] if j==0 else [home,'thatch','store',stall,'cottage',trade,'gable','herbalist'])[k]
                if typ=='border fort':key=['tower','watch','outpost','stable','hall','shed','beacon','tower'][k]
                if typ=='ferry landing' and k>3:break
                add(key,x+ax+rng.uniform(-.9,.9),y+ay+rng.uniform(-1,1))
            for dx,dy in [(-12,-5),(-7,3),(9,7),(6,-8),(-2,10),(-12,6),(11,-7)]:
                prop(tree,x+dx+rng.uniform(-1,1),y+dy,3.25+rng.random()*1.7,True)
            for dx,dy in [(-5,-1),(4,3),(-7,5),(7,-5),(-11,-1),(4,-7)]:
                for k in range(3):prop(rng.choice(['lavender','poppies','hedge','berries','whiteflower']),x+dx+k*.65,y+dy+rng.random()*.5,.65+rng.random()*.42)
            for k,key in enumerate(['merchant','walker','dog','gatherer','walker']):
                dx,dy=[(-3,1.3),(-2,.3),(2,-.3),(6,1),(4,-1)][k];resident(key,x+dx,y+dy, .57 if key=='dog' else 1.17,'walk' if key in ('walker','dog') else 'idle',1.8)
            prop('well',x-5.1,y+3.8,1.8,True)
        for i,building in enumerate(p['buildings']):
            ax=building['x']-cx;ay=building['y']-cy;bw=building['width']
            if building['asset'] in ('barn','dairy','stable') and i%2==0:
                prop('haycart',ax-bw*.47,ay+1.65,2.55,True)
            if building['asset'] in ('store','fishcart','smithy','inn','shed','dairy'):
                prop('cask',ax+bw*.47,ay+.4,.78,True);prop('crate',ax+bw*.61,ay+.65,.73,True)
        if typ in ('capital','border fort') and realm in (2,5,6) or typ=='border fort':
            x,y=ward[0]
            for side in [-1,1]:
                for k in range(5):add('ivywall' if k%3==0 else 'wall',x+side*(5+k*2.4),y-12,False,2.45)
                add('tower',x+side*17.7,y-11,True,3.6)
        if typ not in ('ferry landing','border fort'):
            for j in range(3 if typ in ('capital','city') else 2):
                dx,dy=(off-16,4+j*8) if j<2 else (-off+15,off-11)
                lx,ly=dx+off,dy+off
                if ly+6>=2*off:continue
                box=np.s_[ly:ly+5,lx-5:lx+5];allowed=~(water[box]|used[box]|lane_mask[box])
                land[box][allowed]=(7,20,21)[j]
                if j==0 and realm in (0,1,4,7,8) and allowed.all():
                    trench=np.s_[ly-1:ly,lx-5:lx+4]
                    strip=land[trench]
                    strip[~(water[trench]|used[trench]|lane_mask[trench])]=4
                    water[trench]|=strip==4
                for ix in range(-5,6,2):prop('wattle',dx+ix,dy+5.65,2.05)
                add('shed',dx-8,dy+3)
                resident('sheep',dx-6,dy+1,.72,'graze');resident('peck',dx-6,dy+3,.48,'forage')
        # A stop always keeps an open central standing area. Pre-existing trunk roads remain accessible.
        assert not occupied[cy,cx],p['name']
