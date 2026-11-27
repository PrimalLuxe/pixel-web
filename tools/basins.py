"""Authored drainage, lakes and ridge lines. Each tributary terminates on a receiving course."""
import numpy as np
from PIL import Image,ImageDraw
from scipy.ndimage import binary_dilation, gaussian_filter, zoom
from scipy.interpolate import PchipInterpolator
LAKES=[('Westmere',700,1510,96,62,1),('Lake of Reeds',1660,660,132,64,2),('The Blue Narrows',2360,820,57,114,3),('Linden Water',1330,1660,88,55,4),('Heron Mere',2600,1870,86,58,5)]
# Basins drain in several directions. The Aster and its two main arms end in Westmere.
COURSES=[
 ('Aster',[(820,122),(874,216),(831,316),(892,430),(850,561),(756,650),(707,720),(651,777),(629,868),(550,935),(553,1042),(598,1118),(608,1228),(697,1356),(700,1510)],3,11),
 ('Candle Beck',[(291,233),(295,238),(299,242),(303,252),(304,265),(302,275),(303,283),(312,294),(326,326),(337,370),(323,410),(353,472),(333,529),(388,601),(375,669),(450,735),(521,708),(586,753),(651,777)],3,5),
 ('Harewater',[(146,903),(227,861),(315,885),(414,857),(489,905),(550,935)],3,6),
 ('Briar Run',[(1105,1260),(1010,1238),(953,1305),(860,1300),(785,1341),(697,1356)],3,7),
 ('Silver',[(1274,103),(1220,212),(1248,290),(1206,356),(1300,430),(1412,486),(1455,568),(1550,607),(1660,660)],3,9),
 ('Merrow',[(2085,142),(2060,248),(1954,335),(1934,437),(1878,498),(1852,605),(1760,639),(1660,660)],3,9),
 ('Greywater',[(2890,375),(2785,420),(2730,522),(2611,555),(2572,631),(2470,676),(2432,745),(2360,820)],3,10),
 ('Whitehart Beck',[(2215,333),(2153,449),(2190,543),(2254,584),(2280,701),(2360,820)],3,6),
 ('Raven',[(2893,1082),(2792,1154),(2674,1220),(2590,1299),(2491,1330),(2440,1421),(2509,1540),(2493,1661),(2550,1730),(2600,1870)],4,12),
 ('Iron Beck',[(2950,1530),(2852,1490),(2752,1521),(2645,1499),(2560,1532),(2509,1540)],3,8),
 ('Linden',[(1000,2110),(1018,1993),(1071,1935),(1065,1862),(1155,1815),(1210,1704),(1330,1660)],4,8),
 ('Copper Beck',[(1772,1362),(1730,1454),(1612,1485),(1540,1560),(1436,1577),(1330,1660)],3,8)]
RIDGES=[[(135,500),(230,534),(274,598),(347,660)],[(998,125),(1030,242),(1125,290)],[(2215,126),(2200,267),(2260,347)],[(2810,235),(2850,343),(2790,446)],[(2920,1085),(2810,1144),(2764,1221)],[(2232,1157),(2160,1240),(2150,1368)],[(272,2186),(325,2040),(446,1950)],[(683,2115),(720,1987),(835,1936)],[(1910,2185),(1850,2084),(1760,2040)],[(2870,2010),(2800,1952),(2760,1860)]]
def curve(points):
    p=np.asarray(points,float)
    p=p[np.r_[True,np.any(np.diff(p,axis=0)!=0,axis=1)]]
    if len(p)==1:return [tuple(p[0]),tuple(p[0])]
    u=np.r_[0,np.cumsum(np.linalg.norm(np.diff(p,axis=0),axis=1))]
    q=PchipInterpolator(u,p)(np.linspace(0,u[-1],max(2,int(u[-1]/1.4))))
    return [tuple(row) for row in np.rint(q).astype(int).tolist()]
def landscape(w,h,places):
    y,x=np.ogrid[:h,:w];rng=np.random.default_rng(937120)
    def relief(rows,cols):
        a=gaussian_filter(rng.standard_normal((rows,cols)),.55)
        return zoom(a.astype('f'),(h/rows,w/cols),order=1)[:h,:w]
    broad=relief(28,36);fine=relief(100,135)
    # Rounded corners and interleaved spurs give the range distinct foothills and summits.
    dx=np.abs((x-w/2)/(w*.48));dy=np.abs((y-h/2)/(h*.48))
    margin=(1-(dx**5+dy**5)**.2)*h*.48
    teeth=54+34*np.sin(x/189+y/211)+23*np.cos(x/62-y/119)+broad*31
    dist=margin-teeth
    ridge=Image.new('L',(w,h));dr=ImageDraw.Draw(ridge)
    for i,pts in enumerate(RIDGES):dr.line(curve(pts),fill=1,width=13+i%4*6)
    from scipy.ndimage import distance_transform_edt
    rr=distance_transform_edt(np.asarray(ridge)==0)+broad*9+fine*3
    t=np.zeros((h,w),'B');cover=broad+fine*.27+.22*np.sin(x/139-y/236)
    t[cover>.04]=2;t[cover>.5]=12;t[cover<-.56]=11
    t[(dist<70)|(rr<32)]=3;t[(dist<38)|(rr<16)]=13
    t[(dist<0)|(rr<1)]=8;t[(dist< -29)&((fine>.03)|(dist< -47))]=9
    for p in places:
        # Historical character starting coordinates remain on sheltered land.
        a,b=p['x'],p['y']; yy,xx=np.ogrid[-31:32,-31:32];block=t[b-31:b+32,a-31:a+32];block[(xx*xx+yy*yy<31**2)&np.isin(block,[8,9])]=3
    water=Image.new('L',(w,h));d=ImageDraw.Draw(water)
    for name,pts,start,end in COURSES:
        if name=='Candle Beck':
            for i in range(1,len(pts)):d.line(pts[i-1:i+1],fill=1,width=3 if i<4 else 5)
            continue
        q=curve(pts)
        for j in range(10):
            lo=j*(len(q)-1)//10;hi=(j+1)*(len(q)-1)//10
            d.line(q[lo:hi+1],fill=1,width=round(start+(end-start)*j/9))
    for name,cx,cy,rx,ry,phase in LAKES:
        a=np.linspace(0,np.pi*2,160,endpoint=False);r=1+.17*np.sin(3*a+phase)+.09*np.cos(5*a-phase)+.04*np.sin(11*a)
        d.polygon(list(zip(cx+rx*np.cos(a)*r,cy+ry*np.sin(a)*r)),fill=1)
    wet=np.asarray(water,dtype=bool)&~np.isin(t,[8,9]);t[binary_dilation(wet,iterations=2)&~wet&~np.isin(t,[8,9])]=10;t[wet]=4
    return t
