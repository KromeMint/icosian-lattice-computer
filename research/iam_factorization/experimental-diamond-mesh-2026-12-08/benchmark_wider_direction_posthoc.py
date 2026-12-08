"""Debug only: after a completed timeout, reveal the harness's known direction.
Never feed this direction to a blind solve or count it as a blind record."""
import json,os,subprocess
from pathlib import Path
from verify_chart_orbit_projection import reduced,metric,decode
P=Path(__file__).resolve().parent
r=[json.loads(l) for l in (P/'wider_direction_fresh.jsonl').read_text().splitlines()];f=r[0];N=int(f['N']);s=f['s'];p,q=int(r[2]['p']),int(r[2]['q'])
assert r[1]['status']=='TIMEOUT'
v,w=reduced(s,-q*pow(p,-1,s)%s);x,y=v
if abs(x)>abs(y):x,y=y,x;p,q=q,p
if y<0:x,y=-x,-y
assert metric((x,y))<=(924*s+99)//100
decode(p,q,s,(x,y))
R=subprocess.run([str(P/'fibonacci_direction_wider_postcheck'),str(N),str(s),'1'],env={**os.environ,'AUDIT_Y_START':str(y),'AUDIT_X_START':str(x)},capture_output=True,text=True,check=True)
z=R.stdout.split();assert z[0]=='FACTOR' and int(z[1]) in (p,q)
print(json.dumps(dict(kind='posthoc_known_direction_not_blind',N=str(N),s=s,x=x,y=y,metric=metric((x,y)),factor=str(z[1]),cofactor=str(N//int(z[1])),output=R.stdout.strip())))
