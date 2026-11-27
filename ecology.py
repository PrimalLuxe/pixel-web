"""Deterministic ecological stands. Chunk-local generation uses world-space motifs with shared borders."""
import math
PALETTES=[
 ('orchard','oak','linden','birch'),('willow','birch','linden','fir'),('pine','fir','birch','oak'),
 ('oak','oak','linden','maple'),('linden','oak','copper','birch'),('fir','pine','birch','copper'),
 ('pine','copper','fir','oak'),('blossom','orchard','linden','maple'),('willow','birch','oak','maple')]
def mix(x,y,seed=0):
    n=(x*374761393+y*668265263+seed*2246822519)&0xffffffff
    n=((n^(n>>13))*1274126177)&0xffffffff
    return ((n^(n>>16))&0xffffffff)/4294967296
def stand(x,y):
    return math.sin(x*.086+math.sin(y*.043)*1.7)+.75*math.cos(y*.116-x*.023)+.5*math.sin(x*.041+y*.047)
def generate(catalog,cx,cy):
    x0=cx*64;y0=cy*64;w=catalog.w
    if x0<0 or y0<0 or x0>=w or y0>=catalog.h:return []
    t=catalog.terrain;prov=catalog.provinces;items=[]
    def obj(key,x,y,size,foot=None):
        item=dict(asset=key,x=round(x,2),y=round(y,2),width=round(size,2))
        if foot:item['foot']=foot
        if key=='log':item['featureId']=f'timber/{int(x*100)}/{int(y*100)}'
        return item
    # Static parcels have individually authored planting. Woods can reach their outskirts.
    parcels=catalog.parcels.get((cx,cy),())
    def settled(x,y):
        return any(l<x<r and u<y<b for l,u,r,b in parcels)
    for gy in range(y0,y0+64,2):
        for gx in range(x0,x0+64,2):
            u=mix(gx,gy);v=mix(gx,gy,7);x=gx+.18+u*1.61;y=gy+.18+v*1.61
            idx=int(y)*w+int(x);code=t[idx];realm=prov[idx]//4
            if code in (1,4,5,7,14,17,18,19,20,21,22,23,25,26,27) or settled(x,y):continue
            if code==24:
                if v<.09:items.append(obj('pg-boulder' if u>.43 else 'pg-reeds',x,y,1.05+v))
                continue
            if code in (8,9):
                ridge_x,ridge_y=gx//8,gy//6
                if gx%8==2*int(mix(ridge_x,ridge_y,127)*4) and gy%6==2*int(mix(ridge_x,ridge_y,221)*3):
                    key=(('frostcrest','icecrest','greycrest') if code==9 else ('westpeak','twinpeak','greycrest'))[int(v*3)]
                    items.append(obj(key,x,y,8.5+u*6.1))
                elif v<.17 and u<.30:items.append(obj('fir',x,y,2.5+u*2))
                continue
            if code==16:
                if gx%4==0:items.append(obj('rockwall' if u<.56 else 'rockface',x,y,4+v*2.2))
                continue
            sw=stand(x,y);pick=mix(gx,gy,13)
            if code in (2,12):
                # Dense crowns in the interior. Paths of light separate adjacent groves.
                density=(.51 if code==12 else .33)+sw*.19
                if u<density:
                    key=PALETTES[realm][min(3,int(pick*4))]
                    if realm in (0,3,4,7) and pick>.88 and sw>.48:
                        items.append(obj('copse',x,y,5.2+v*1.8,[.62,.40]))
                    else:items.append(obj(key,x,y,3.15+v*2.25,[.52,.34]))
                    continue
                if u<density+.13:
                    key='log' if pick<.08 else 'stump' if pick<.17 else 'berries' if pick<.45 else 'sapling' if pick<.64 else 'hedge'
                    items.append(obj(key,x,y,1.05+v*1.2,[.62,.24] if key=='log' else None))
                elif u>.985 and sw<.15:items.append(dict(asset='grazedeer' if v<.68 else 'stag',x=round(x,2),y=round(y,2),height=1.24))
            elif code in (3,13):
                ridge=math.sin(x*.12+y*.08)+.65*math.cos(y*.17)
                if code==13 and ridge>.9 and u<.62:
                    items.append(obj('quarryspur' if pick<.35 else 'outcrop',x,y,2.05+v*2.8,[.96,.55]))
                elif u<.18 and sw>.2:items.append(obj(PALETTES[realm][int(pick*4)],x,y,2.7+v*1.7,[.48,.32]))
                elif u<.14:items.append(obj('boulder' if pick<.4 else 'tuft',x,y,.8+v))
            elif code==10:
                if u<.47:items.append(obj('reeds' if pick>.25 else 'rush',x,y,.7+v*.75))
                elif u<.55:items.append(obj('willow',x,y,3.2+v,[.55,.32]))
            elif sw>1.2 and u<.42:
                items.append(obj(PALETTES[realm][int(pick*4)],x,y,3.1+v*1.7,[.48,.32]))
            elif sw>.25 and u<.21:
                items.append(obj(['grassflowers','poppies','tuft','whiteflower','lavender'][int(pick*5)],x,y,.47+v*.67))
            elif u<.084:
                items.append(obj('log' if pick<.17 else 'boulder' if pick<.44 else 'tuft',x,y,.7+v*.83))
    return items
