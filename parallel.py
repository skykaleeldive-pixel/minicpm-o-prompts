import concurrent.futures,json,pathlib,subprocess,shutil,time
m=json.load(open('weights.json'))
x=next(i for i in m['siblings'] if i['rfilename']=='MiniCPM-o-5_5-Q4_K_M.gguf')
p=pathlib.Path('models',x['rfilename']).with_suffix('.part')
url=f"https://huggingface.co/{m['id']}/resolve/{m['sha']}/{x['rfilename']}"
def fetch(a):
 b=min(a+128000000,x['size'])
 t=pathlib.Path(f'models/{a}.chunk')
 for _ in range(8):
  if t.exists() and t.stat().st_size==b-a:return t
  subprocess.run(['curl','--max-time','300','-fsSL','-r',f'{a}-{b-1}','--max-filesize',str(b-a),'-o',str(t),url])
  if t.exists() and t.stat().st_size==b-a:return t
  time.sleep(3)
 raise Exception(a)
with concurrent.futures.ThreadPoolExecutor(8) as pool,p.open('ab') as out:
 for t in pool.map(fetch,range(p.stat().st_size,x['size'],128000000)):
  with t.open('rb') as src:shutil.copyfileobj(src,out)
  out.flush()
  t.unlink()
  print(out.tell(),flush=True)
