"""Resolve local street tie-ins against the built footprints, including the legacy village parcel."""
from collections import deque
from footprints import rectangles
import math
import numpy as np
from scipy.ndimage import label
ROAD=(1,5,14,17,18,19)
def stitch(t,world):
    labels,_=label(t==5)
    centers=world['bridges']+[world['places'][world['benchmark']]['crossing']]
    expected={labels[int(b['y']),int(b['x'])] for b in centers}
    assert 0 not in expected and len(expected)==len(centers)
    t[(labels>0)&~np.isin(labels,list(expected))]=4
    solid=np.isin(t,[4,8,9,16,22,23,27])
    for place in world['places']:
        for o in place['buildings']+place['props']:
            for l,u,r,v in rectangles(o):
                solid[math.ceil(u-.72):math.floor(v-.28)+1,math.ceil(l-.72):math.floor(r-.28)+1]=True
    # This is the same rail restriction applied during server movement at Candle Beck.
    b=centers[-1];y=int(b['y']);solid[y-1:y,b['channelLeft']:b['channelRight']]=True;solid[y+1:y+2,b['channelLeft']:b['channelRight']]=True
    paths=[]
    def network():
        ids,_=label(np.isin(t,ROAD)&~solid);main=int(np.argmax(np.bincount(ids.ravel())[1:]))+1
        return ids==main
    linked=network()
    for p in world['places']:
        start=(p['x'],p['y'])
        if linked[start[1],start[0]]:continue
        assert not solid[start[1],start[0]],p['name']
        queue=deque([start]);parents={start:None}
        while queue:
            x,y=queue.popleft()
            if linked[y,x]:break
            for dx,dy in [(1,0),(0,1),(-1,0),(0,-1)]:
                a,b=x+dx,y+dy
                if (a,b) not in parents and not solid[b,a]:parents[a,b]=(x,y);queue.append((a,b))
        else:raise ValueError('Unreachable stop '+p['name'])
        q=(x,y);trail=[]
        while q is not None:
            x,y=q;trail.append([x,y])
            if t[y,x] not in ROAD:t[y,x]=17
            q=parents[q]
        paths.append(dict(stop=p['id'],tiles=len(trail)));linked=network()
    world['accessRepairs']=paths
    assert all(linked[p['y'],p['x']] for p in world['places'])
