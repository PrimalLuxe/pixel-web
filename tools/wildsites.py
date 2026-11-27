"""Small authored places in the gaps between the major roads. The approach follows dry ground."""
import math
from collections import deque
import numpy as np
from scipy.ndimage import distance_transform_edt
from tools.access import ROAD
def build(t,w):
    clear=~np.isin(t,[4,5,8,9,16])
    for p in w['places']:
        r=p['extent']+8;clear[p['y']-r:p['y']+r,p['x']-r:p['x']+r]=False
    clearance=distance_transform_edt(clear)
    road_dist=distance_transform_edt(~np.isin(t,ROAD))
    designs=[
      ('Rowan Fold',410,1270,[2,12], [('foresterhouse',-3,-1.4,6),('copse',6,-2,6.4),('haycart',1,2.5,2.3),('log',-6,1.4,1.8),('wattle',4.2,3.8,2.1),('wattle',6.3,3.8,2.1)]),
      ('Whitehart Saddle',2520,443,[3,13], [('watch',-3.5,-2,4.1),('outcrop',-8,-1,4.6),('quarryspur',5,-3,4.0),('fir',7,2,4.7),('beacon',2.8,2.9,2.4)]),
      ('The Shepherds’ Rest',740,1810,[0,2,3,11], [('thatch',-4.3,-1,5.1),('stable',4.4,-2.2,5.9),('haycart',1.8,2.6,2.7),('wattle',-6.2,4.8,2),('wattle',-4.2,4.8,2),('cask',-1.6,-.7,.84)]),
      ('The Seven Lindens',1550,1870,[0,2,12], [('linden',-7,-4,5),('linden',-1,-6,5.3),('linden',4,-5,4.6),('linden',8,-1,5.3),('linden',7,5,4.8),('linden',-7,4,4.9),('linden',-10,0,4.8),('log',-3.7,3.0,2.0),('lavender',4.6,3.4,1.3)]),
      ('The Stonecutters’ Turn',2540,1270,[3,13], [('smithy',-4,-2,5.5),('shed',3,-3,3.7),('quarryspur',8,-1,4.3),('outcrop',-8,2,4.3),('haycart',3,3.7,2.7),('crate',-1.1,-1.5,.9)])]
    sites=[]
    for name,sx,sy,types,items in designs:
        valid=(clearance>12)&(road_dist>12)&(road_dist<65)&np.isin(t,types)
        yy,xx=np.where(valid[max(0,sy-150):sy+151,max(0,sx-150):sx+151])
        if not len(xx):raise ValueError('No dry site for '+name)
        i=np.argmin((xx-150)**2+(yy-150)**2);x=int(xx[i]+sx-150);y=int(yy[i]+sy-150)
        start=(x,y);stack=deque([start]);parents={start:None}
        while stack:
            a,b=stack.popleft()
            if t[b,a] in ROAD:break
            for da,db in [(1,0),(0,1),(-1,0),(0,-1)]:
                q=a+da,b+db
                if clear[q[1],q[0]] and q not in parents:parents[q]=(a,b);stack.append(q)
        else:raise ValueError(name+' lacks a trail')
        q=a,b
        while q is not None:
            a,b=q
            if t[b,a] not in ROAD:t[b,a]=18
            q=parents[q]
        objs=[]
        for key,dx,dy,size in items:
            o=dict(asset=key,x=x+dx,y=y+dy,width=size)
            if key not in ('lavender',):o['foot']=[round(size*(.13 if key in ('copse','fir','linden') else .65),2),round(min(1,size*.15),2)]
            objs.append(o)
        if 'Shepherd' in name:
            for dx,dy in [(-3,2),(-5,2.6),(-4,3.6)]:objs.append(dict(asset='sheep',x=x+dx,y=y+dy,height=.75,action='graze',travel=0))
        sites.append(dict(name=name,x=x,y=y,objects=objs))
        w['landmarks'].append(dict(name=name,x=x,y=y))
    w['wildSites']=sites
