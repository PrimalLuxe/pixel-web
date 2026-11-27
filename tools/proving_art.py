"""Pack original approved frames without trimming, flipping, or inventing intermediate poses."""
import hashlib,json,shutil,sys
from pathlib import Path
from PIL import Image
ROOT=Path(__file__).resolve().parents[1]
def digest(path):return hashlib.sha256(path.read_bytes()).hexdigest()
def build(sources,benchmark):
    target=ROOT/'assets/proving';target.mkdir(exist_ok=True)
    bundle=next((sources/'07').iterdir());manifest=json.loads((bundle/'manifest.json').read_text())
    out={'archive':'Nine_Realms_Custom_Animations.zip','anchor':manifest['anchor'],'frameSize':160,'actions':{},'assets':{},'pages':{},'sources':{}}
    def source(path,archive,rel):
        ident=archive+'/'+rel
        if ident not in out['sources']:
            dest=target/'originals'/archive/rel;dest.parent.mkdir(parents=True,exist_ok=True);shutil.copyfile(path,dest)
            out['sources'][ident]={'file':str(dest.relative_to(ROOT)),'sha256':digest(path),'dimensions':Image.open(path).size}
        return ident
    ids={}
    for k,item in manifest['sources'].items():
        p=bundle/item['file'];assert digest(p)==item['sha256'];ids[k]=source(p,out['archive'],item['file'])
    def save(im,name,active):
        dest=target/(name+'.png');im.save(dest);out['pages'][name]={'path':str(dest.relative_to(ROOT)),'sha256':digest(dest),'active':active}
    for name,dirs in manifest['animations'].items():
        im=Image.new('RGBA',(max(len(v['frames']) for v in dirs.values())*160,640));out['actions'][name]={}
        active=name in ('unarmed_idle','unarmed_walk','unarmed_run','shield_idle','shield_walk')
        for row,d in enumerate('SNWE'):
            v=dirs[d];seq=[]
            for j,entry in enumerate(v['provenance']):
                f=entry['file'];p=bundle/f;assert digest(p)==entry['sha256']==digest(benchmark/f)
                frame=Image.open(p);assert frame.mode=='RGBA' and frame.size==(160,160) and frame.getbbox()
                im.paste(frame,(j*160,row*160));key=f'{name}-{d}-{j}';seq.append(key)
                out['assets'][key]={**entry,'source':ids[entry['source']],'page':name,'rect':[160*j,160*row,160,160],'anchors':{'feet':[.5,.8125]},'validation':'benchmark locomotion' if active else 'registered candidate; future action only','scale':4.65,'layer':'actor','foot':[.44,.44]}
            out['actions'][name][d]={'fps':v['fps'],'frames':seq,'loop':v['loop']}
        save(im,name,active)
    pack=[];lookup={p.name:p for num in ('01','05','06') for p in (sources/num).rglob('*.png')}
    def scene(key,img,record):
        img.thumbnail((448,448),Image.Resampling.NEAREST);pack.append((key,img,record))
    for key,a in manifest['scenery'].items():
        f=bundle/a['file'];assert digest(f)==a['sha256']==digest(benchmark/a['file'])
        p=lookup[Path(a['source']).name];ident=source(p,a['archive'],a['source'])
        scene('pg-'+key,Image.open(f).convert('RGBA'),{**a,'source':ident})
    crops=[
      ('windtree','coastal_vegetation_pixel_art_sheet.png',(9,19,419,379)),
      ('seagrass','coastal_vegetation_pixel_art_sheet.png',(15,553,261,746)),
      ('net','coastal_dockside_pixel_art_asset_sheet.png',(6,494,215,652)),
      ('rope','coastal_dockside_pixel_art_asset_sheet.png',(1109,377,1224,474)),
      ('fishcrate','coastal_dockside_pixel_art_asset_sheet.png',(13,215,171,338)),
      ('anchor','coastal_dockside_pixel_art_asset_sheet.png',(6,642,131,793)),
      ('beam','detailed_cave_mining_props_sprite_sheet.png',(8,407,310,624)),
      ('caverock','detailed_cave_mining_props_sprite_sheet.png',(785,853,982,1042)),
      ('stalagmites','detailed_cave_mining_props_sprite_sheet.png',(949,628,1170,829)),
      ('cavebench','detailed_cave_mining_props_sprite_sheet.png',(518,857,779,1077)),
      ('pit-boards','detailed_cave_mining_props_sprite_sheet.png',(510,415,793,619)),
      ('slate','detailed_cave_mining_props_sprite_sheet.png',(872,949,891,963)),
      ('rail','mining_railway_pixel_art_sprites.png',(220,366,550,550)),('lamp','mining_railway_pixel_art_sprites.png',(735,0,970,345)),
      ('torch','mining_railway_pixel_art_sprites.png',(296,0,455,346)),('cart','medieval_mine_transport_sprite_sheet.png',(369,0,699,282)),
      ('smelter','medieval_mining_industry_sprite_sheet.png',(0,325,294,634)),('foundry','medieval_mining_industry_sprite_sheet.png',(850,663,1448,1086)),
      ('pier','pixel_art_dock_tile_set.png',(388,45,944,621)),('quaygate','coastal_kingdom_harbor_gatehouse.png',None),
      ('harborview','a_highly_detailed_pixel_art_top_down_isometric_li.png',None)]
    for key,fn,box in crops:
        p=lookup[fn];num='06' if key in ('beam','pit-boards','cavebench','slate','caverock','stalagmites','rail','lamp','torch','cart','smelter','foundry') else '05';base=next((sources/num).iterdir());ident=source(p,base.name+'.zip',str(p.relative_to(base)))
        im=Image.open(p).convert('RGBA');box=box or (0,0,*im.size);img=im.crop(box)
        if key=='harborview':
            save(img,key,False);out['loadingIllustration']=dict(source=ident,page=key);continue
        b=img.getbbox()
        if key in ('windtree','seagrass','net','rope','fishcrate','anchor'):
            import numpy as np
            from scipy.ndimage import label,find_objects,binary_dilation
            original=np.asarray(img.getchannel('A'));labels,n=label(original>40)
            group=int(np.argmax(np.bincount(labels.ravel())[1:]))+1
            keep=binary_dilation(labels==group,iterations=3);img.putalpha(Image.fromarray(np.where(keep,original,0).astype('uint8')));b=img.getbbox()
        crop=[box[0]+b[0],box[1]+b[1],box[0]+b[2],box[1]+b[3]]
        scene('pg-'+key,img.crop(b),dict(source=ident,crop=crop,file=fn))
    sheet=Image.new('RGBA',(2048,4096));x=y=h=0
    for k,im,r in pack:
        if x+im.width>2048:x=0;y+=h+2;h=0
        sheet.paste(im,(x,y));out['assets'][k]={**r,'rect':[x,y,*im.size],'page':'scenery','validation':'source crop inspected','layer':'scenery or material','scale':'per placed object','foot':'per placed object'}
        x+=im.width+2;h=max(h,im.height)
    assert y+h<=sheet.height;save(sheet.crop((0,0,2048,y+h)),'scenery',True)
    (target/'registry.json').write_text(json.dumps(out,separators=(',',':')))
if __name__=='__main__':build(Path(sys.argv[1]).resolve(),Path(sys.argv[2]).resolve())
