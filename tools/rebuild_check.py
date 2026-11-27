"""Rebuild in a clean directory and compare bytes with the delivered installation."""
import hashlib,shutil,subprocess,sys,tempfile
from pathlib import Path
root=Path(__file__).resolve().parents[1]
with tempfile.TemporaryDirectory() as folder:
    dest=Path(folder)
    for d in ['assets','Nine_Realms_Visual_Vault','tools']:shutil.copytree(root/d,dest/d)
    for f in ['generate_world.py','footprints.py','scenery.py','ecology.py','feature_types.py']:shutil.copy(root/f,dest/f)
    for job in ['tools/extract.py','generate_world.py']:subprocess.run([sys.executable,job],cwd=dest,check=True)
    for name in ['asset_registry.json','assets/vault.png','terrain.bin','provinces.bin','world.json','atlas.png','borders.png','world_manifest.json','patrols.json']:
        digest=lambda p:hashlib.sha256((p/name).read_bytes()).hexdigest()
        assert digest(dest)==digest(root),name
        print('PASS isolated rebuild',name,digest(dest))
