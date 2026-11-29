"""Package the local game, startup verifier and the files they actually consume."""
import json,zipfile,sys
from pathlib import Path
root=Path(__file__).resolve().parents[1]
def read(name):return json.loads((root/name).read_text())
files=set('README.md START_WINDOWS.bat START_INSPECTION_WINDOWS.bat launch.py server.py navigation.py integrity.py footprints.py scenery.py landscape_state.py transit.py feature_types.py ecology.py tools/patrols.py index.html interface.css game.js art.js render.js style.css world_manifest.json assets/arrival/admiralty.png records/audit_status.json records/animation_disposition.json'.split())
manifest=read('world_manifest.json')
files.update(manifest['inputs']);files.update(manifest['outputs'])
for base in ['', 'Nine_Realms_Visual_Vault/']:
    f=base+'asset_registry.json';files.add(f)
    for source in read(f)['sources']:files.add('Nine_Realms_Visual_Vault/'+source['path'])
reg=read('asset_registry.json');files.add(reg['atlas']['path'])
files.update(s['path'] for s in reg['supplemental_sources'])
files.update('assets/sprites/'+k+'.png' for k in reg['assets'])
f='assets/proving/registry.json';files.add(f);r=read(f)
files.update(s['file'] for s in r['sources'].values());files.update(s['path'] for s in r['pages'].values())
with zipfile.ZipFile(sys.argv[1],'w',zipfile.ZIP_DEFLATED,compresslevel=3) as z:
    for f in sorted(files):z.write(root/f,'Nine_Realms/'+f)
