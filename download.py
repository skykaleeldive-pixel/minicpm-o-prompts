import json,hashlib,subprocess,concurrent.futures,pathlib
m=json.load(open('weights.json'))
def get(x):
 n=x['rfilename']
 if '/' not in n and n!='MiniCPM-o-5_5-Q4_K_M.gguf':return
 p=pathlib.Path('models',n)
 p.parent.mkdir(exist_ok=True,parents=True)
 t=p.with_suffix('.part')
 if not p.exists() and (not t.exists() or t.stat().st_size!=x["size"]):
  subprocess.run(['curl','-fsSL','--retry','6','-C','-','-o',str(t),f"https://huggingface.co/{m['id']}/resolve/{m['sha']}/{n}"],check=True)
 with (p if p.exists() else t).open('rb') as f:
  if hashlib.file_digest(f,'sha256').hexdigest()!=x['lfs']['sha256']:raise ValueError(n)
 if not p.exists():t.rename(p)
 print('verified',n,flush=True)
with concurrent.futures.ThreadPoolExecutor(4) as pool:list(pool.map(get,m['siblings']))
