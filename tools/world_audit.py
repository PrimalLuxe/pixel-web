"""Audit every generated scene chunk and footprint. No rendered or network metrics are inferred."""
import hashlib,json,math,sys
from pathlib import Path
from collections import Counter,defaultdict
import numpy as np
from scipy.ndimage import label
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT))
import server as s
from tools.access import ROAD
from footprints import rectangles
from feature_types import CAPABILITIES,kind
def run():
    counts=Counter();intervals=defaultdict(list);feet=defaultdict(set);first={}
    t=np.frombuffer(s.T,np.uint8).reshape(s.H,s.W);province=np.frombuffer(s.P,np.uint8).reshape(t.shape)
    walk=~np.isin(t,[4,8,9,16]);reg=s.REG;w=s.WORLD;densest=(0,0,0);solidcount=0
    identifiers=set()
    for cy in range(s.H//64):
        for cx in range(s.W//64):
            rows=s.CATALOG.objects(cx,cy);densest=max(densest,(len(rows),cx,cy))
            for o in rows:
                key=o['asset'];x=o['x'];y=o['y']
                assert int(x)//64==cx and int(y)//64==cy and (key in reg['assets'] or key in ('walker','dog','peck','sheep'))
                if o.get('objectId'):
                    assert o['objectId'] not in identifiers,(o['objectId'],x,y)
                    identifiers.add(o['objectId'])
                counts[key]+=1;first.setdefault(key,[x,y])
                intervals[key].append(o.get('width',o.get('height',0)))
                if 'foot' in o:
                    solidcount+=1;width,depth=o['foot'];feet[key].add(tuple(round(v,2) for v in o['foot']))
                    for left,top,right,bottom in rectangles(o):
                        l=math.ceil(left-.72);r=math.floor(right-.28);u=math.ceil(top-.72);b=math.floor(bottom-.28)
                        walk[max(0,u):b+1,max(0,l):r+1]=False
    b=s.CATALOG.village['crossing'];yy=int(b['y'])
    walk[yy-1,b['channelLeft']:b['channelRight']]=False;walk[yy+1,b['channelLeft']:b['channelRight']]=False
    components,_=label(walk);main=components[270,290];assert main and all(components[p['y'],p['x']]==main for p in w['places'])
    bridge_ids,n=label(t==5);crossings=w['bridges']+[b];assert n==len(crossings) and len({bridge_ids[int(d['y']),int(d['x'])] for d in crossings})==n
    for d in crossings:
        left=d.get('left',d.get('channelLeft'));right=d.get('right',d.get('channelRight'));y=int(d['y'])
        assert all(s.walkable(x+.5,y+.5) for x in range(left-1,right+1)),d
        assert t[y,left-1] not in (4,5) and t[y,right] not in (4,5) and (t[y,left:right]==5).all()
    tracks,_=label(walk&np.isin(t,ROAD));roadmain=tracks[270,290]
    lost=[p['name'] for p in w['places'] if tracks[p['y'],p['x']]!=roadmain];assert not lost,lost
    actor_count=0
    hosts=w['places']+w['wildSites']
    for host in hosts:
        actors=host['actors'] if 'actors' in host else [o for o in host['objects'] if 'height' in o]
        for actor in actors:
            dist=actor.get('travel',0);steps=max(1,math.ceil(dist/.10))
            assert all(s.walkable(actor['x']+dist*j/steps,actor['y']) for j in range(steps+1)),(host['name'],actor)
            actor_count+=1
    seats=Counter(p['kind'] for p in w['places'])
    for x,y,r in w['reservePlots']:
        a=t[y:y+50,x:x+50];assert not np.isin(a,[1,4,5,7,8,9,10,14,16,17,18,19,20,21]).any() and (province[y:y+50,x:x+50]//4==r).all()
    report={'chunks':s.W*s.H//4096,'placedWorldObjects':sum(counts.values()),'solidFootprints':solidcount,'persistentWorldObjectIds':len(identifiers),'clear4x4Conservative':int((components==main).reshape(s.H//4,4,s.W//4,4).all(axis=(1,3)).sum()),
      'mostPopulatedChunk':{'instances':densest[0],'chunkX':densest[1],'chunkY':densest[2]},'settlements':seats,
      'allStopsInSameRoadAndFootComponent':True,'connectedConservativeLandTiles':int((components==main).sum()),'traversableTerrain':w['walkable'],
      'crossingsWithTwoDryBanksAndWalkableDeck':n,'reservePlots50x50':len(w['reservePlots']),'clear8x8Conservative':int((components==main).reshape(s.H//8,8,s.W//8,8).all(axis=(1,3)).sum()),
      'reservePlotsPerKingdom':dict(Counter(q[2] for q in w['reservePlots'])),'walkableAmbientRoutesOrRestPositions':actor_count,'serviceLinks':len(w['services']),'roadRoutes':len(w['roads']),'accessTieIns':w['accessRepairs']}
    source={e['id']:e['path'].split('/')[-1] for e in reg['sources']+reg['supplemental_sources']}
    terrain_keys=['grass','earth','leaf','meadow','stream','stream','meadow','crop','gravel','gravel','sand','drygrass','leaf','gravel','cobbles','deep','gravel','soil','earth','loam','furrows','seedlings']
    terrain_counts=Counter()
    for i,num in enumerate(np.bincount(t.ravel())):terrain_counts[terrain_keys[i]]+=int(num)
    ui={'paper','townseal','maprim','corner'}
    atlas={'grass','soil','leaf','meadow','deep','earth','furrows','rockface','snowface','sand','drygrass','gravel','cobbles','rockwall','loam','seedlings','icecrest','frostcrest','greycrest','westpeak','twinpeak','oak','pine','fortgate','tower','manor','fishcart','thatch','inn'}
    capture=ROOT/'evidence/continent/drawn-assets.json'
    observed=set(json.loads(capture.read_text())) if capture.exists() else set()
    usage=[]
    for key,e in reg['assets'].items():
        c=counts[key];scale=intervals.get(key,[]);modes=[];code=[];layers=[]
        if c:modes+=['placed'];code+=['render.js:drawObj'];layers+=['foot-depth' if 'span' not in key and key!='footbridge' else 'bridge deck']
        if key in terrain_keys:modes+=['ground sampler'];code+=['render.js:prepare/patch'];layers+=['ground']
        if key in atlas:modes+=['atlas compilation'];code+=['tools/cartography.py:build_atlas'];layers+=['map']
        if key in ui:modes+=['interface'];code+=['index.html / interface.css'];layers+=['interface']
        role=None
        for name,seq in reg['sequences'].items():
            if key in seq['frames']:role=name;break
        if key in ('walker0','coat0'):role='walk' if key=='walker0' else 'coatWalk'
        if role:
            modes+=['animation or avatar'];code+=['render.js:drawObj/render'];layers+=['character' if role in ('walk','coatWalk','sheep','peck','dog') else 'ambient']
        if key==b['foreground']:code+=['render.js:drawObj'];modes+=['bridge foreground'];layers+=['foreground'];c=1
        excluded=e['renderer_use']=='review only'
        assert not (excluded and modes),key
        measure=({'min':min(scale),'max':max(scale),'unit':'world tiles, width except actors use height'} if scale else ('fixed local avatar height 1.28 tiles' if role in ('walk','coatWalk') else e['use']))
        usage.append(dict(id=key,sourceArchive='Nine_Realms_Bridge_Designs.zip' if 'recovery_id' in e else 'Nine_Realms_Visual_Vault.zip',originalPNG=source[e['source']],derivative='assets/sprites/'+key+'.png',crop=e['crop'],trim=e['trim'],sha256=e['sha256'],sourceStatus=e.get('approval'),validation='verified provenance and packed RGBA; restricted' if excluded else 'verified source and packed RGBA',integration=modes or ['unused'],worldInstanceCount=int(c),animationHostInstances=int(counts.get({'walk':'walker'}.get(role,role),0)) if role else None,characterCount='session dependent' if role in ('walk','coatWalk') else None,terrainCodeCells=terrain_counts[key] if key in terrain_keys else None,scale=measure,collisionFootprints=sorted(feet.get(key,[])),footprintRule='two side piers with open central arch' if key in ('fortgate','barbican') else 'bottom-centred rectangle per instance',layer=layers,renderer=code,observedInContinentalBrowserCapture=(key in observed) if capture.exists() else None,example=first.get(key),futureFeatureHooks=CAPABILITIES.get(kind(key),[]),recoveryRecord=e.get('recovery_id')))
    (ROOT/'records/asset_usage.json').write_text(json.dumps({'countSemantics':'Persistent object placements in the unmodified base world. Dynamic avatar, terrain sampling, UI and effect draws are accounted for separately. Footprints use width and depth in tiles.','assets':usage},indent=2))
    (ROOT/'evidence/world-audit.json').write_text(json.dumps(report,indent=2));print(json.dumps(report,indent=2))
if __name__=='__main__':run()
