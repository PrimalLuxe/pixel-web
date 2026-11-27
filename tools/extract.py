"""Extract only registered, unretouched Vault pixels. Coordinates are source pixels, right/bottom exclusive."""
from pathlib import Path
import hashlib, json, sys
import numpy as np
from PIL import Image, ImageDraw
from scipy import ndimage as nd
ROOT=Path(__file__).resolve().parents[1]
VAULT=ROOT/'Nine_Realms_Visual_Vault'
sources=json.loads((VAULT/'asset_registry.json').read_text())['sources']
def digest(p): return hashlib.sha256(p.read_bytes()).hexdigest()
sheets={}
for src in sources:
    p=VAULT/src['path']
    assert digest(p)==src['sha256'],src['id']
    im=Image.open(p); im.load()
    assert list(im.size)==src['dimensions'] and im.mode==src['mode']
    sheets[src['id']]=im
assets={}
folder=ROOT/'assets'/'sprites';folder.mkdir(parents=True,exist_ok=True)
def cut(key,source,box,mode='alpha',use='scenery'):
    x,y,x2,y2=box
    assert 0<=x<x2<=1448 and 0<=y<y2<=1086 and key not in assets
    a=np.array(sheets[source].crop(box))
    alpha=a[:,:,3]
    if mode=='opaque':
        assert alpha.min()>188,(key,alpha.min())
        alpha[:]=255
    else:
        if mode=='frame':
            keep=np.zeros(alpha.shape,bool)
            keep[4:12,9:-9]=True;keep[-13:-5,10:-9]=True
            keep[8:-8,4:13]=True;keep[8:-8,-13:-4]=True
            for yy in (0,alpha.shape[0]-22):
                for xx in (0,alpha.shape[1]-22):keep[yy:yy+22,xx:xx+22]=True
            alpha[~keep]=0;alpha[alpha<45]=0
        elif mode=='parchment':
            rgb=a[:,:,:3].astype(float)
            mask=~((rgb[:,:,0]>199)&(rgb[:,:,1]>171)&(rgb[:,:,2]>128))
            labels,total=nd.label(mask)
            keep=labels==np.argmax(np.bincount(labels.ravel())[1:])+1
            keep=nd.binary_fill_holes(keep)
            # Nearby interior highlights keep their original color.
            alpha[~keep]=0; alpha[keep]=255
        elif mode=='foliage':
            # The pale matte on this source is semitransparent, including holes between branches.
            alpha[alpha<216]=0; alpha[alpha>=216]=255
            rgb=a[:,:,:3].astype(float)
            pale=(rgb.mean(axis=2)>162)&(rgb.max(axis=2)-rgb.min(axis=2)<45)
            exterior=nd.binary_propagation(alpha==0,mask=(alpha==0)|pale)
            alpha[exterior]=0
        else:
            alpha[alpha<38]=0
            alpha[alpha>=225]=255
    if mode=='ridge-silhouette':
        # Clip straight tile joins along natural foot slopes. Retain only original painted pixels.
        h,w=alpha.shape
        contour=[(0,.65),(.04,.55),(.14,.38),(.23,.16),(.44,0),(.72,0),(.89,.29),(.965,.49),(1,.68),(.96,.77),(.91,.77),(.88,.83),(.79,.84),(.75,.9),(.67,.87),(.61,.94),(.54,.91),(.48,.97),(.41,.93),(.32,.97),(.27,.91),(.20,.92),(.13,.86),(.1,.87),(.05,.78),(.02,.78)]
        mask=Image.new('1',(w,h));ImageDraw.Draw(mask).polygon([(round(px*(w-1)),round(py*(h-1))) for px,py in contour],fill=1);alpha[~np.asarray(mask,bool)]=0
    if key=='foresterhouse':alpha[:30,:209]=0
    if key=='westpeak':alpha[:5,:]=0
    if key=='icecrest':
        skyline=[(0,66),(35,45),(65,31),(83,29),(96,18),(109,9),(114,12),(128,27),(148,44),(174,64)]
        for ix in range(alpha.shape[1]):
            cut_y=int(np.interp(ix,[q[0] for q in skyline],[q[1] for q in skyline]))
            alpha[:cut_y,ix]=0
    if mode=='near-rail':
        # This matte follows the existing painted timber and abutments. It changes only alpha.
        matte=Image.new('1',(a.shape[1],a.shape[0])); pen=ImageDraw.Draw(matte)
        for poly in NEAR_RAIL:pen.polygon(poly,fill=1)
        alpha[~np.asarray(matte,bool)]=0
    if mode=='foliage' or key in ('snowrange','mist','calf','ram','ewe','cat','crest'):
        # Reject disconnected strips of the engraved frame and neighboring silhouettes.
        if key=='snowrange':
            alpha[:19,:66]=0;alpha[:19,122:]=0
        if key=='mist':alpha[:15,105:]=0
        labels,n=nd.label(alpha>0,np.ones((3,3)))
        sizes=np.bincount(labels.ravel());sizes[0]=0
        alpha[labels!=sizes.argmax()]=0
    out=Image.fromarray(a)
    trim=(0,0,out.width,out.height) if mode=='near-rail' else out.getchannel('A').getbbox()
    assert trim is not None,key
    out=out.crop(trim);p=folder/(key+'.png');out.save(p,optimize=True)
    assets[key]=dict(source=source,crop=list(box),trim=list(trim),transformation=mode,sha256=digest(p),size=list(out.size),use=use,approval='original approved; derivative pending owner review')
def row(source,items,mode='alpha',use='scenery'):
    for key,box in items.items():cut(key,source,box,mode,use)
row('SETTLEMENT',dict(cottage=(8,8,217,212),thatch=(222,17,454,212),gable=(455,11,697,212),manor=(705,2,960,212),herbalist=(963,0,1186,212),longhouse=(1190,1,1443,212),inn=(7,211,299,443),smithy=(301,214,565,443),barn=(566,220,847,443),dairy=(847,213,1148,443),stable=(1150,246,1443,443),produce=(4,451,209,589),cheese=(211,456,349,590),cloth=(530,454,716,589),fishcart=(721,456,921,591),well=(938,456,1063,590),shed=(1073,458,1259,588),store=(1261,457,1445,590),tower=(23,590,173,790),watch=(186,600,359,788),hall=(373,633,579,785),outpost=(588,609,830,784),beacon=(1058,607,1187,781),gatehouse=(1193,613,1438,784),wall=(150,796,267,881),ivywall=(390,794,534,883),fence=(880,808,988,883),wattle=(990,805,1111,883),banner=(1241,792,1296,884),palisade=(765,801,881,882),fortgate=(5,886,232,1070),arch=(688,950,880,1064),coveredbridge=(882,928,1080,1064),footbridge=(1082,948,1274,1065),stonebridge=(1276,943,1444,1058)))
row('STYLE',dict(haycart=(872,559,1153,718),cask=(1196,591,1301,714),crate=(1302,610,1408,717),foresterhouse=(622,207,1021,546),barbican=(1028,212,1425,563),copse=(283,235,619,537),marketflag=(1095,211,1170,254)),use='world architecture, working-yard furnishings and woodland')
row('NATURE',dict(oak=(43,62,236,246),linden=(235,65,400,246),maple=(399,66,566,246),blossom=(567,69,729,246),copper=(730,66,886,246),willow=(882,66,1027,246),birch=(1028,61,1158,246),orchard=(1156,75,1285,246),pine=(32,262,145,405),fir=(342,263,445,405),sapling=(848,306,922,395),hedge=(32,426,146,512),berries=(786,426,894,512),whiteflower=(33,546,115,619),poppies=(180,546,254,620),lavender=(316,542,390,619),reeds=(935,534,1010,621),stump=(713,641,823,727),log=(42,745,218,830),boulder=(193,839,339,917),outcrop=(411,937,545,1053)), 'foliage')
row('MOUNTAIN',dict(rockwall=(301,105,390,205),rockface=(391,101,482,204),snowface=(667,99,756,205),range=(370,746,553,830),snowrange=(1257,722,1434,830),crag=(832,629,917,709),clifftop=(789,111,868,204)))
row('MOUNTAIN',dict(westpeak=(198,751,365,829),twinpeak=(555,749,722,828),greycrest=(728,750,899,827),frostcrest=(1080,744,1255,828),icecrest=(1258,720,1433,828),quarryspur=(275,629,365,708)), 'ridge-silhouette','natural ridgeline')
row('GROUND',dict(grass=(43,32,106,90),meadow=(452,34,512,86),leaf=(37,106,101,170),drygrass=(40,184,104,244),soil=(41,258,105,312),earth=(123,259,187,313),gravel=(42,392,106,445),cobbles=(40,456,105,513),furrows=(42,523,106,577),seedlings=(200,524,265,577),crop=(447,523,510,577),loam=(40,325,105,381),sand=(40,591,105,653)), 'opaque','terrain material')
row('WATER',dict(stream=(23,24,111,58),deep=(24,132,111,215),shallows=(120,24,211,108),mist=(10,747,244,835)),use='water and ambient')
for i,box in enumerate([(758,326,818,371),(823,326,898,371),(902,326,990,371),(992,320,1084,371),(1087,314,1185,371),(1190,313,1293,372),(1300,311,1430,373)]):cut('ripple'+str(i),'WATER',box,use='expanding water ring frame')
for i,box in enumerate([(37,58,94,166),(193,178,227,235),(239,178,277,235),(284,178,321,235),(327,178,362,235)]):cut('walker'+str(i),'HUMAN',box,'parchment','citizen idle or walk frame')
for i,box in enumerate([(36,376,82,438),(194,378,236,438),(240,378,278,438),(283,378,322,438),(325,378,365,438)]):
    cut('coat'+str(i),'HUMAN',box,'parchment','red cloak citizen idle or walk frame')
row('HUMAN',dict(baker=(101,58,174,165),miller=(299,58,380,165),merchant=(96,266,162,365),guard=(30,469,106,570),gatherer=(962,62,1025,165),traveler=(221,260,300,365),herder=(754,58,827,165)),'parchment','village resident')
row('ANIMAL',dict(ewe=(54,145,141,213),ram=(139,145,225,213),calf=(874,62,983,149),hen=(1030,143,1098,208),cat=(962,689,1060,808),stag=(6,667,150,837),grazedeer=(6,928,99,992)))
for k,boxes in {'sheep':[(38,279,128,335),(134,279,226,335),(234,283,321,336),(327,277,424,336)],'peck':[(1021,210,1089,274),(1096,210,1174,274),(1178,210,1257,274),(1261,210,1342,274)],'dog':[(421,827,543,904),(546,824,668,904),(670,825,793,904),(797,823,915,904)]}.items():
    for i,box in enumerate(boxes):cut(k+str(i),'ANIMAL',box,use='animal activity frame')
row('UI',dict(crest=(115,6,214,74),paper=(811,798,907,833),corner=(1292,928,1358,998),divider=(1063,937,1269,967),ribbon=(1064,728,1188,922),loadvista=(571,87,847,181),townseal=(299,932,433,1067),panel=(1161,637,1433,731),leafcorner=(1363,934,1431,997),edge=(525,733,540,919)),use='interface trim or paper')
cut('maprim','UI',(1279,287,1432,438),'frame','live minimap border; baked map and controls removed')
row('NATURE',dict(tuft=(1014,938,1086,994),grassflowers=(1174,940,1241,996),rush=(790,548,853,619)), 'foliage')
for i,(x,y,x2,y2) in enumerate([(1094,976,1118,990),(1151,974,1176,990),(1204,973,1230,987),(1257,971,1283,986),(1314,973,1332,986),(1359,974,1379,986)]):
    cut('leafdrift'+str(i),'VFX',(x,y,x2,y2),'parchment','ambient leaf animation frame')
for i,x in enumerate([139,169,198,227,256,286,314,340]):
    cut('rain'+str(i),'VFX',(x-6,806,x+7,821),'parchment','light rain frame')
NEAR_RAIL=[
 [(45,51),(60,45),(100,28),(139,19),(139,24),(104,32),(62,51),(46,57)],
 [(45,42),(60,36),(102,18),(139,10),(139,15),(105,23),(63,42),(45,48)],
 [(59,29),(61,27),(66,27),(68,31),(67,56),(64,60),(59,58)],
 [(99,19),(102,16),(106,17),(108,20),(107,43),(103,46),(99,44)],
 [(134,9),(137,6),(142,7),(143,10),(143,35),(137,38),(134,35)],
 [(3,49),(15,48),(32,53),(50,57),(62,59),(100,43),(139,36),(157,37),(176,37),(183,40),(187,84),(157,88),(143,80),(119,76),(112,68),(110,60),(103,57),(90,59),(78,66),(67,82),(68,94),(52,101),(7,92)]]
cut('footbridge-front','SETTLEMENT',(1082,959,1271,1060),'near-rail','depth layer of the existing Alder Vale footbridge')
assets['footbridge-front']['retained_source_polygons']=NEAR_RAIL
# The owner supplied these two separate original bridge sheets and their recovery archive.
extra=ROOT/'assets/supplemental'
bridge_sources=[]
for original in sorted((extra/'source').glob('*.png')):
    ident=original.stem
    bridge_sources.append(dict(id=ident,path=str(original.relative_to(ROOT)),sha256=digest(original),dimensions=list(Image.open(original).size)))
for key,rec in json.loads((extra/'selected.json').read_text()).items():
    original=extra/'source'/rec['source_sheet']
    candidate=extra/'recovered'/(key+'.png')
    assert digest(candidate)==rec['sha256'] and digest(original)==rec['source_sha256']
    im=Image.open(candidate).convert('RGBA');trim=im.getchannel('A').getbbox();im=im.crop(trim)
    src=Image.open(original).convert('RGBA').crop(rec['foreground_source_box'])
    pixels=np.asarray(im);visible=pixels[:,:,3]>0
    assert src.size==im.size and np.array_equal(np.asarray(src)[:,:,:3][visible],pixels[:,:,:3][visible])
    p=folder/(key+'.png');im.save(p,optimize=True)
    assets[key]=dict(source=original.stem,crop=rec['foreground_source_box'],trim=[0,0,*im.size],transformation='source-alpha extraction with recovered exterior removed',sha256=digest(p),size=list(im.size),use='shore infrastructure' if key=='lake-pier' else 'walkable bridge',approval='individual visual and technical inspection',recovery_id=rec['id'],recovery_path=rec['path'],recovery_sha256=rec['sha256'])
# One packed texture page keeps the client from issuing a request for every crop.
page=Image.new('RGBA',(2048,4096));x=y=line=0
for key,entry in assets.items():
    im=Image.open(folder/(key+'.png'));w,h=im.size
    if x+w+2>page.width:x=0;y+=line+2;line=0
    assert y+h<=page.height
    page.paste(im,(x,y));entry['rect']=[x,y,w,h];x+=w+2;line=max(line,h)
page=page.crop((0,0,2048,y+line)); page.save(ROOT/'assets'/'vault.png',optimize=True)
excluded={'panel':'contains baked tip text','edge':'partial scroll edge','loadvista':'illustrative loading reference only','mist':'contains stationary trees within the fog crop','crest':'attached parchment along lower edge','marketflag':'flag belongs to adjoining gatehouse'}
for key,entry in assets.items():
    entry['renderer_use']='review only' if key in excluded else 'candidate for owner review'
    if key in excluded:entry['restriction']=excluded[key]
sequences={
 'coatWalk':dict(frames=['coat1','coat2','coat3','coat4'],fps=6,anchor='bottom center'),
 'walk':dict(frames=['walker1','walker2','walker3','walker4'],fps=6,anchor='bottom center'),
 'dog':dict(frames=['dog'+str(n) for n in range(4)],fps=6,anchor='bottom center; stable body width'),
 'sheep':dict(frames=['sheep'+str(n) for n in [0,0,1,2,2,2,3,3,2,1]],fps=3,anchor='bottom center; stable body width'),
 'peck':dict(frames=['peck'+str(n) for n in [0,0,1,2,2,2,3,3,2,1]],fps=3,anchor='bottom center; stable body width'),
 'ripple':dict(frames=['ripple'+str(n) for n in range(7)],seconds_per_frame=.23,anchor='water surface center'),
 'leafdrift':dict(frames=['leafdrift'+str(n) for n in range(6)],seconds_per_frame=.35,anchor='canopy'),
 'rain':dict(frames=['rain'+str(n) for n in range(8)],cycle_seconds=.25,anchor='world coordinates')}
for key,e in assets.items():
    if key.startswith(('walker','coat')):
        e['anchors']={'feet':[.5,1],'head':[.5,.12],'back':[.30,.43],'hand':[.66,.60]}
        e['attachmentStatus']='normalized sockets; garment-specific alignment awaits matching source poses'
    if e['renderer_use']!='review only':e['renderer_use']='source-verified candidate; see records/asset_usage.json for integration'
manifest=dict(schema=3,sequences=sequences,processing='tools/extract.py; trim coordinates relative to source crop; proportional nearest-neighbor sprite scale; horizontal reflection for leftward travel',original_registry='Nine_Realms_Visual_Vault/asset_registry.json',sources=sources,supplemental_sources=bridge_sources,atlas={'path':'assets/vault.png','sha256':digest(ROOT/'assets'/'vault.png')},assets=assets)
(ROOT/'asset_registry.json').write_text(json.dumps(manifest,indent=2)+'\n')
print(f'{len(sources)} locked originals; {len(assets)} source-registered crops; packed {page.size}')
