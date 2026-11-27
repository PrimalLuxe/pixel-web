"""Inventory additional supplied archives; older frozen intake remains in records/intake.csv."""
import csv,hashlib,json,sys
from pathlib import Path
from PIL import Image
ROOT=Path(__file__).resolve().parents[1]
def run(extracted):
    data=json.loads((ROOT/'assets/proving/registry.json').read_text())
    raw={q['sha256'] for q in data['sources'].values()}
    frames={q['sha256']:q for q in data['assets'].values() if q.get('sha256')}
    with (ROOT/'records/proving_intake.csv').open('w',newline='') as dest:
        table=csv.writer(dest);table.writerow(['archive','file','width','height','alpha_min','alpha_max','function','validation','integration','sha256'])
        for i in ('05','06','07'):
            base=next((extracted/i).iterdir())
            for file in sorted(p for p in base.rglob('*') if p.is_file()):
                digest=hashlib.sha256(file.read_bytes()).hexdigest();dims=['']*4;purpose='source record';status='enumerated';use='records only'
                if file.suffix.lower()=='.png':
                    with Image.open(file) as im:
                        dims=[*im.size,*im.convert('RGBA').getchannel('A').getextrema()]
                    purpose=str(file.relative_to(base).parent);status='readable PNG';use='unused'
                    if digest in raw:status='checked original';use='source of registered artwork'
                    if digest in frames:
                        entry=frames[digest];status=entry['validation'];use='live page' if data['pages'][entry['page']]['active'] else 'registered future sequence'
                table.writerow([base.name+'.zip',str(file.relative_to(base)),*dims,purpose,status,use,digest])
if __name__=='__main__':run(Path(sys.argv[1]))
