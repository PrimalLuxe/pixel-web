"""Authored tidal frontage at the existing Greyhaven spawn. Coordinates are world tiles."""
import numpy as np
from PIL import Image,ImageDraw

def compose(t,w):
    cap=w['places'][10]
    # Fill and excavate the three wharf terraces within the pre-existing inlet.
    def paint(points,code):
        xs,ys=zip(*points);x=min(xs);y=min(ys)
        part=t[y:max(ys)+1,x:max(xs)+1]
        img=Image.fromarray(part.copy())
        ImageDraw.Draw(img).polygon([(a-x,b-y) for a,b in points],fill=code)
        part[:]=np.asarray(img)
    paint([(2565,482),(2573,481),(2575,484),(2572,491),(2564,492)],23)
    paint([(2555,483),(2561,482),(2565,484),(2567,486),(2570,486),(2570,489),(2566,489),(2566,492),(2560,492),(2559,489),(2555,488)],14)
    paint([(2552,485),(2554,484),(2563,494),(2563,497),(2561,497),(2560,494)],17)
    # North-facing jetty with its stem overlapping the dry terrace.
    origin=(2569.5,487.5);width=7.5
    pier=next(p for p in w['piers'] if p['site']==10 and p['y']>470)
    for x,y in pier['tiles']:
        if t[y,x]==26:t[y,x]=23
    for o in cap['props']:
        if o['asset']=='pg-pier' and o['y']>470:o.update(x=origin[0],y=origin[1],width=width)
        if o['asset']=='pg-trader' and o['y']>470:o.update(x=2576.4,y=483.6,width=7.8)
        if o['asset']=='pg-skiff' and o['y']>475:o.update(x=2573.4,y=488.3,width=3.3)
    cells=[]
    for y in range(479,487):
        for x in range(2565,2574):
            u=(x+.5-origin[0])/width;v=(y+.5-origin[1])/width
            if (abs(u)<.16 and -.88<v<-.05) or (abs(u)<.42 and -.89<v<-.63):
                cells.append([x,y]);t[y,x]=26
    pier.update(x=origin[0],y=origin[1],tiles=cells)
    for o in cap['buildings']:
        if o['asset']=='pg-fishmarket' and abs(o['x']-2562)<2:o.update(x=2561.8,y=483.7,width=5)
        if o['asset']=='pg-cottage' and abs(o['x']-2562.5)<1:o.update(asset='store',x=2562.5,y=495,width=6.3,foot=[4.4,1.05])
    def prop(asset,x,y,width):
        cap['props'].append(dict(asset=asset,x=x,y=y,width=width))
    for obj in [('pg-net',2563.2,484.1,1.55),('pg-fishcrate',2563.9,484.3,1.15),
                ('pg-rope',2568,487.5,1),('pg-anchor',2567.1,488.7,1.35),
                ('pg-cask',2564.6,493.5,.95),('pg-crate',2564.1,493.7,1.15),
                ('pg-fishcrate',2559.8,492.8,1),('pg-lamp',2566,486.4,1)]:
        prop(*obj)
    for name,x,y in [('Fishmongers’ Steps',2561,485),('Admiralty Packet Berth',2569,481),
                     ('Customs Warehouse',2561,491),('East Beacon',2565,481)]:
        w['landmarks'].append(dict(name=name,x=x,y=y))
    w['walkable']=int((~np.isin(t,[8,9,16,22,27])).sum())

def sculpt_islands(t,w):
    """Extend existing island terrain into two separately authored headlands."""
    from scipy.ndimage import distance_transform_edt
    outlines=[
        [(-37,-10),(-33,-15),(-22,-16),(-17,-22),(-11,-21),(-7,-14),(1,-12),(11,-17),(21,-16),(29,-10),(23,-7),(13,-7),(10,-3),(5,-1),(-9,-1),(-14,-2),(-21,-7),(-29,-7)],
        [(-15,-4),(-13,-15),(-8,-21),(-5,-33),(0,-40),(3,-37),(4,-26),(10,-23),(13,-15),(21,-13),(25,-8),(20,-6),(11,-10),(6,-9),(5,-2)]]
    for i,outline in enumerate(outlines):
        site=w['places'][58+i];cx,cy=site['x'],site['y']
        radius=48
        box=t[cy-radius:cy+radius+1,cx-radius:cx+radius+1]
        im=Image.new('L',(2*radius+1,2*radius+1));d=ImageDraw.Draw(im)
        d.polygon([(radius+x,radius+y) for x,y in outline],fill=1)
        mask=np.asarray(im)>0
        shore=distance_transform_edt(~mask)
        sea=np.isin(box,[22,23,24])
        box[sea&(shore<=3.2)]=23;box[sea&(shore<=1.5)]=24
        box[mask]=3 if i==0 else 13
        def trail(points):
            image=Image.fromarray(box.copy())
            ImageDraw.Draw(image).line([(x+radius,y+radius) for x,y in points],fill=18,width=2)
            box[:]=np.asarray(image)
        if i==0:
            trail([(0,1),(-2,-4),(-8,-6),(-14,-9),(-24,-11)])
            objects=[('pg-windtree',-30,-11,5.3),('pg-windtree',-26,-13,4.8),('pg-pine',-16,-14,6),
                     ('pg-cottage',-23,-12,5),('pg-net',-24,-10,1.8),('pg-skiff',-33,-5,3.3),
                     ('pg-seagrass',-31,-7,1.45),('pg-seagrass',-29,-6,.9)]
            name='West Netmakers’ Cove';dest=(-24,-11)
        else:
            trail([(0,1),(3,-4),(1,-11),(-3,-15),(1,-19),(-2,-24),(0,-31)])
            objects=[('pg-lighthouse',0,-32,7),('pg-boulder',-7,-23,3.8),('pg-boulder',-5,-28,2.7),
                     ('pg-boulder',3,-35,3),('watch',6,-18,4),('pg-rope',2,-30,1.1)]
            name='Needle Head Light';dest=(0,-31)
        for key,x,y,width in objects:
            structure=key in ('pg-cottage','pg-lighthouse','watch')
            obj=dict(asset=key,x=cx+x,y=cy+y,width=width)
            if structure:obj['foot']=[width*.65,width*.15]
            site['buildings' if structure else 'props'].append(obj)
        w['landmarks'].append(dict(name=name,x=cx+dest[0],y=cy+dest[1]))
    w['walkable']=int((~np.isin(t,[8,9,16,22,27])).sum())

def open_eastern_sound(t,w):
    """Join the tidal basin to the eastern mountain coast, leaving Highwatch on its headland."""
    from scipy.ndimage import distance_transform_edt
    left,top,right,bottom=2702,365,2850,547
    area=t[top:bottom,left:right]
    outline=[(2709,394),(2728,389),(2740,380),(2752,384),(2764,379),(2771,368),
             (2785,375),(2795,389),(2806,395),(2825,394),(2837,408),(2844,422),
             (2838,439),(2823,452),(2821,465),(2832,477),(2846,486),(2840,497),
             (2818,496),(2800,489),(2788,494),(2780,505),(2785,519),(2773,534),
             (2764,541),(2754,535),(2755,521),(2749,512),(2736,510),(2727,499),
             (2734,488),(2745,482),(2744,467),(2737,459),(2739,443),(2730,432),
             (2717,421),(2708,413)]
    im=Image.new('1',(right-left,bottom-top))
    ImageDraw.Draw(im).polygon([(x-left,y-top) for x,y in outline],fill=1)
    mask=np.asarray(im,bool)
    yy,xx=np.mgrid[top:bottom,left:right]
    depth=distance_transform_edt(mask)-distance_transform_edt(~mask)+1.4*np.sin(xx*.21+yy*.18)
    editable=~np.isin(area,[5,8,9,14,16,26])
    # Keep the older basin water where the two contours meet.
    for code,threshold in [(24,-1.4),(23,0),(22,3.1)]:
        keep=np.isin(area,[22,23] if code==24 else [22] if code==23 else [])
        area[(depth>threshold)&editable&~keep]=code
    for x,y,_ in w['reservePlots']:
        if x<right and x+50>left and y<bottom and y+50>top:
            assert not np.isin(t[y:y+50,x:x+50],[22,23,24]).any(),'Reserved plot overlaps sound'
    w['walkable']=int((~np.isin(t,[8,9,16,22,27])).sum())

def chart_passages(t,w):
    """Chart navigable centre lines through the sound, keeping hulls clear of the banks."""
    from scipy.ndimage import distance_transform_edt
    import heapq
    import math
    lx,ly=2520,315
    wet=np.isin(t[ly:550,lx:2860],[22,23])
    clearance=distance_transform_edt(wet)
    cost=np.where(clearance>=2,1+2/np.maximum(clearance,1),np.inf)
    docks={}
    for s in (10,58,59,60):
        pier=next(d for d in w['piers'] if d['site']==s)
        yy,xx=np.where(np.isfinite(cost))
        i=np.argmin((xx+lx-pier['x'])**2+(yy+ly-pier['y']+2)**2)
        docks[s]=(int(yy[i]),int(xx[i]))
    for r in w['services']:
        if r['kind']!='ferry' or r['a'] not in docks or r['b'] not in docks:continue
        start,end=docks[r['a']],docks[r['b']]
        queue=[(0,0,start)];parents={start:None};distance={start:0}
        while queue:
            _,travelled,node=heapq.heappop(queue)
            if node==end:break
            if travelled>distance[node]:continue
            for dy,dx in ((0,1),(0,-1),(1,0),(-1,0),(1,1),(1,-1),(-1,1),(-1,-1)):
                y,x=node[0]+dy,node[1]+dx
                if not (0<=y<cost.shape[0] and 0<=x<cost.shape[1]):continue
                length=travelled+math.hypot(dx,dy)*cost[y,x]
                if length>=distance.get((y,x),math.inf):continue
                distance[y,x]=length;parents[y,x]=node
                heapq.heappush(queue,(length+math.dist((y,x),end),length,(y,x)))
        cells=[];node=end
        while node is not None:
            cells.append(node);node=parents[node]
        cells.reverse()
        keep=[cells[0]]
        for i in range(1,len(cells)-1):
            a,b,c=cells[i-1:i+2]
            if (b[0]-a[0],b[1]-a[1])!=(c[0]-b[0],c[1]-b[1]):keep.append(b)
        keep.append(cells[-1])
        r['course']=[[x+lx+.5,y+ly+.5] for y,x in keep]
        length=sum(math.dist(a,b) for a,b in zip(keep,keep[1:]))
        r['seconds']=max(10,math.ceil(length/6))

def lay_shipwright_road(t,w):
    """Connect the market, chandlers' court and slipways along the dry edge of the inlet."""
    line=[(2560,485),(2560,481),(2564,477),(2567,473),(2569,469),(2573,465),
          (2573,461),(2576,457),(2580,453),(2584,449),(2587,446),(2591,444),(2595,442),(2598,441)]
    x0,y0=2557,437
    part=t[y0:489,x0:2602]
    im=Image.new('1',(part.shape[1],part.shape[0]))
    ImageDraw.Draw(im).line([(x-x0,y-y0) for x,y in line],fill=1,width=3,joint='curve')
    walk=np.asarray(im)&~np.isin(part,[4,5,8,9,14,16,22,23,26,27])
    part[walk]=17
    site=w['places'][10]
    for key,x,y,width in [('store',2570,459.8,5.5),('pg-cottage',2575.7,455.1,4.6)]:
        site['buildings'].append(dict(asset=key,x=x,y=y,width=width,foot=[width*.7,width*.15]))
    for key,x,y,width in [('pg-rope',2571.6,460.6,1.2),('pg-cask',2568.4,460.2,.85),
                          ('pg-crate',2569.3,460.6,1.1),('pg-net',2576.8,456,1.5)]:
        site['props'].append(dict(asset=key,x=x,y=y,width=width))
    court=dict(name='Chandlers’ Court',x=2573,y=461)
    site['districts'].append(court.copy())
    w['landmarks'].append(court)
