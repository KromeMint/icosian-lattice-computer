from concurrent.futures import ThreadPoolExecutor
import subprocess,time,json
from pathlib import Path
P=Path(__file__).resolve().parent
r=[x for x in json.loads((P/'inputs.json').read_text()) if x['bits']==256][0]
configs=[(250000,16384,24),(500000,16384,24),(500000,32768,24),(800000,32768,24),(800000,65536,24),(1200000,32768,24),(500000,32768,48),(800000,32768,12)]
def go(c):
 t=time.monotonic();p=subprocess.run([str(P/'diamond_mesh_v3'),str(r['N']),'2',*map(str,c),'1000','1','1'],text=True,capture_output=True)
 print(c,round(time.monotonic()-t,3),p.returncode,p.stdout.strip(),p.stderr.splitlines()[-1:],flush=True)
with ThreadPoolExecutor(max_workers=2) as pool:list(pool.map(go,configs))
