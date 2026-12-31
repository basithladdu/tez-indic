"""Packs public/ into one Cloudflare Worker and uploads it. Needs CLOUDFLARE_API_TOKEN and CLOUDFLARE_ACCOUNT_ID."""
import hashlib, json, os, pathlib, subprocess, tempfile
T={'.html':'text/html; charset=utf-8','.js':'text/javascript; charset=utf-8','.txt':'text/plain; charset=utf-8','.json':'application/json','.svg':'image/svg+xml','.jpg':'image/jpeg','.webp':'image/webp','.png':'image/png','.mp4':'video/mp4'}
root=pathlib.Path(__file__).parent; files=sorted(p for p in (root/'public').rglob('*') if p.is_file())
imports,rows,form=[],[],[]
for i,p in enumerate(files):
    name='/'+p.relative_to(root/'public').as_posix()
    imports.append(f"import f{i} from './f{i}.bin'")
    rows.append(f"{json.dumps(name)}:[f{i},{json.dumps(T[p.suffix])},'\"{hashlib.sha256(p.read_bytes()).hexdigest()[:16]}\"']")
    form+=['-F',f'./f{i}.bin=@{p};filename=./f{i}.bin;type=application/octet-stream']
js='\n'.join(imports)+'\nconst FILES={'+',\n'.join(rows)+'}\n'+(root/'worker.js').read_text()
with tempfile.TemporaryDirectory() as d:
    (pathlib.Path(d)/'worker.mjs').write_text(js)
    meta=json.dumps({'main_module':'worker.mjs','compatibility_date':'2026-12-01'})
    a=os.environ['CLOUDFLARE_ACCOUNT_ID']
    out=subprocess.run(['curl','-sS','-X','PUT',f'https://api.cloudflare.com/client/v4/accounts/{a}/workers/scripts/tez-indic','-H','Authorization: Bearer '+os.environ['CLOUDFLARE_API_TOKEN'],
      '-F',f'metadata={meta};type=application/json','-F',f'worker.mjs=@{d}/worker.mjs;filename=worker.mjs;type=application/javascript+module',*form],capture_output=True,text=True)
r=json.loads(out.stdout); print(r['success'],r['errors'],len(files),'files')
