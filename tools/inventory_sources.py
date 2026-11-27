"""Audit physically extracted project sources. Run with the four numbered extraction directories."""
import argparse, csv, hashlib, json
from collections import Counter
from pathlib import Path
from PIL import Image
ROOT=Path(__file__).resolve().parents[1]
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def audit(source):
    groups=[next((source/f'{i:02d}').glob('*')) for i in range(1,5)]
    recovery=groups[2];register=json.loads((recovery/'registry.json').read_text())
    registry=json.loads((ROOT/'asset_registry.json').read_text())
    indexed={row[k]:row for row in register for k in ['path','raw_path']}
    originals={f.name:f for d in (groups[0],groups[1],groups[3]) for f in d.rglob('*.png')}
    for s in registry['sources']:
        assert sha(groups[0]/s['path'])==s['sha256']
    for s in json.loads((recovery/'source_manifest.json').read_text()):
        assert sha(originals[s['source_sheet']])==s['sha256']
    old={s['id']:s['path'].split('/')[-1] for s in registry['sources']}
    active={old[a['source']] for a in registry['assets'].values() if a['source'] in old and a['renderer_use']!='review only'}
    records=[]
    for d in groups:
        for p in sorted(d.rglob('*')):
            if not p.is_file():continue
            name=str(p.relative_to(d));entry=indexed.get(name,{}) if d==recovery else {}
            typ=entry.get('type','source sheet' if p.suffix=='.png' else 'project record')
            dim='';alpha='';state='enumerated';checksum=sha(p)
            if p.suffix.lower() in ('.png','.jpg','.jpeg'):
                with Image.open(p) as im:
                    im.load();dim=f'{im.width}x{im.height}';rgba=im.convert('RGBA');alpha=str(rgba.getchannel('A').getextrema());state='decoded'
                    if entry:
                        if name==entry['path']:
                            assert checksum==entry['sha256'] and list(im.size)==[entry['width'],entry['height']]
                            state='recovery checksum and dimensions verified'
                        else:
                            with Image.open(originals[entry['source_sheet']]) as src:
                                assert src.convert('RGBA').crop(entry['source_cell']).tobytes()==rgba.tobytes(),name
                            state='exact original RGBA crop'
            records.append([d.name,name,entry.get('source_sheet',p.name),dim,alpha,typ,entry.get('status',''),state,'source for existing derivatives' if p.name in active else 'not integrated at intake',checksum])
    with (ROOT/'records/intake.csv').open('w') as f:
        w=csv.writer(f);w.writerow(['archive_root','filename','source','dimensions','alpha_range','function','source_review','validation','integration_at_intake','sha256']);w.writerows(records)
    print(len(records),'files enumerated;',len(register),'source cells and exports verified;',len(originals),'original PNG files')
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('extractions',type=Path);audit(p.parse_args().extractions)
