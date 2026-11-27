"""Verify the packaged directional pixels against the untouched playable reference, and export scenery crops."""
import hashlib,json,sys,csv
from pathlib import Path
from PIL import Image
root=Path(__file__).resolve().parents[1];folder=root/'assets/proving'
data=json.loads((folder/'registry.json').read_text());out=folder/'crops';out.mkdir(exist_ok=True)
pages={k:Image.open(root/v['path']) for k,v in data['pages'].items() if k!='harborview'}
stats={'frames':0,'scenery':0}
for k,e in data['assets'].items():
 x,y,w,h=e['rect'];im=pages[e['page']].crop((x,y,x+w,y+h));assert im.getbbox() and e['source'] in data['sources']
 if 'anchors' in e:
  f=root/'playground'/e['file'];assert hashlib.sha256(f.read_bytes()).hexdigest()==e['sha256']
  assert Image.open(f).convert('RGBA').tobytes()==im.tobytes() and e['anchors']['feet']==[.5,.8125];stats['frames']+=1
 else:
  im.save(out/(k+'.png'));stats['scenery']+=1
for clip,directions in data['actions'].items():
 assert set(directions)==set('NWSE') and all(v['fps']>0 and all(k in data['assets'] for k in v['frames']) for v in directions.values())
print('PASS',stats,'source checksums, exact frame pixels, action timing, direction and anchors')
