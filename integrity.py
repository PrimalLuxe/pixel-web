"""Standard-library startup integrity checks. Bundled trusted baselines are never modified here."""
import hashlib,json
from pathlib import Path
def verify(root):
    root=Path(root);vault=root/'Nine_Realms_Visual_Vault'
    src=json.loads((vault/'asset_registry.json').read_text());reg=json.loads((root/'asset_registry.json').read_text())
    if len(src['sources'])!=10 or src['sources']!=reg['sources']:raise ValueError('Vault source registry mismatch')
    def check(p,h):
        if hashlib.sha256(p.read_bytes()).hexdigest()!=h:raise ValueError('Integrity check failed for '+p.name)
    for s in src['sources']:check(vault/s['path'],s['sha256'])
    ids={s['id'] for s in src['sources']}
    for extra in reg.get('supplemental_sources',[]):
        check(root/extra['path'],extra['sha256']);ids.add(extra['id'])
    for key,s in reg['assets'].items():
        if s['source'] not in ids:raise ValueError('Unknown source for '+key)
        check(root/'assets'/'sprites'/(key+'.png'),s['sha256'])
    check(root/reg['atlas']['path'],reg['atlas']['sha256'])
    addon=json.loads((root/'assets/proving/registry.json').read_text())
    for item in addon['sources'].values():check(root/item['file'],item['sha256'])
    for page in addon['pages'].values():check(root/page['path'],page['sha256'])
    geom=json.loads((root/'world_manifest.json').read_text())
    for group in ['inputs','outputs']:
        for name,h in geom[group].items():check(root/name,h)
    return len(reg['assets'])
if __name__=='__main__':print('PASS verified original sheets,',verify(Path(__file__).parent),'cropped assets, packed texture, geography and map outputs.')
