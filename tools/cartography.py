"""Atlas samples the simulation grid with textures and map-scale cutouts from the registered originals."""
import numpy as np
from PIL import Image
from scipy.ndimage import maximum_filter
def build_atlas(terrain,provinces,world,root):
    h,w=terrain.shape;scale=2
    grid=terrain[::scale,::scale];realm=provinces[::scale,::scale]//4
    yy,xx=np.indices(grid.shape);result=np.zeros((*grid.shape,3),np.uint8)
    path=root/'assets'/'sprites'
    def pic(k):return Image.open(path/(k+'.png'))
    names=['grass','soil','leaf','meadow','deep','earth','grass','furrows','rockface','snowface','sand','drygrass','leaf','gravel','cobbles','deep','rockwall','earth','soil','loam','furrows','seedlings','deep','stream','sand','gravel','stream','rockwall']
    for i,key in enumerate(names):
        mask=grid==i;im=np.asarray(pic(key).convert('RGB').resize((24,24),Image.Resampling.BOX))
        # Sample inside mountain faces to keep the map's base opaque.
        if i in (8,9,16):im=im[12:23,6:20]
        sample=im[(yy[mask]//2)%im.shape[0],(xx[mask]//2)%im.shape[1]]
        result[mask]=(.43*sample+.57*im.mean(axis=(0,1))).astype(np.uint8)
    # A one-pixel functional kingdom boundary and widened road inscriptions keep routes legible at fit zoom.
    border=np.zeros(grid.shape,bool);border[:,1:]=realm[:,1:]!=realm[:,:-1];border[1:,:]|=realm[1:,:]!=realm[:-1,:]
    result[border&~np.isin(grid,[4,8,9])]=(67,48,28)
    road=maximum_filter((grid==1).astype(np.uint8),size=2)>0;result[road]=(197,169,111)
    atlas=Image.fromarray(result).convert('RGBA')
    cache={}
    def stamp(key,x,y,width):
        if (key,width) not in cache:
            im=pic(key);cache[key,width]=im.resize((width,max(1,round(width*im.height/im.width))),Image.Resampling.LANCZOS)
        im=cache[key,width];atlas.alpha_composite(im,(x-im.width//2,y-im.height+2))
    rng=np.random.default_rng(183)
    for y in range(10,grid.shape[0],9):
        for x in range(10,grid.shape[1],11):
            a=x+int(rng.integers(-4,5));b=y+int(rng.integers(-3,4));a=min(grid.shape[1]-1,a);b=min(grid.shape[0]-1,b);t=grid[b,a]
            if t in (8,9) and rng.random()<.68:
                keys=['icecrest','frostcrest','greycrest'] if t==9 else ['westpeak','twinpeak','greycrest']
                stamp(keys[int(rng.integers(3))],a,b,int(rng.integers(16,27)))
            if t in (2,12) and rng.random()<.75:stamp('pine' if realm[b,a] in [1,2,5,6] else 'oak',a,b,9)
    for p in world['places']:
        key={'capital':'fortgate','border fort':'tower','city':'manor','town':'inn','ferry landing':'fishcart','village':'thatch'}[p['kind']]
        stamp(key,p['x']//2,p['y']//2,22 if p['kind']=='capital' else 11)
    atlas.convert('RGB').save(root/'atlas.png',optimize=True)
    # Administrative overlay encodes territory coordinates. The map defaults to this view;
    # hiding it reveals the exact same physical terrain and road geometry.
    political=np.zeros((*realm.shape,4),np.uint8)
    for r in world['realms']:
        color=r['color'];mask=(realm==r['id']) & ~np.isin(grid,[4,5,8,9,22,23])
        political[mask]=(*[int(color[j:j+2],16) for j in [1,3,5]],82)
    outline=(maximum_filter(border.astype(np.uint8),size=3)>0) & ~np.isin(grid,[4,5,8,9,22,23])
    political[outline]=[89,43,26,190]
    Image.fromarray(political).save(root/'borders.png',optimize=True)
    import hashlib,json
    def hash_file(name):return hashlib.sha256((root/name).read_bytes()).hexdigest()
    manifest={'world_source':'generate_world.py','art_source':'asset_registry.json','renderer':'tools/cartography.py',
      'inputs':{name:hash_file(name) for name in ['world.json','terrain.bin','provinces.bin','asset_registry.json','patrols.json','assets/proving/registry.json']},
      'outputs':{name:hash_file(name) for name in ['atlas.png','borders.png']},
      'atlas_transform':'geographic masks filled with registered Vault textures; proportionate settlement, mountain and forest stamps; road and boundary navigation lines',
      'border_transform':'functional geographic ownership overlay from province grid; no illustration'}
    (root/'world_manifest.json').write_text(json.dumps(manifest,indent=2)+'\n')
