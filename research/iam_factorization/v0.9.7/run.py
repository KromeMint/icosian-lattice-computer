import argparse,json
from scheduler import solve
p=argparse.ArgumentParser()
p.add_argument('N',type=int)
for name,default in [('lift-width',256),('fold-width',64),('max-gaps',4096),('work-cap',None)]:
    p.add_argument('--'+name,type=int,default=default)
p.add_argument('--mode',choices=['cycle','terminal'],default='cycle')
p.add_argument('--policy',choices=['all','scalar','original','compressed'],default='all')
p.add_argument('--backend',choices=['gmp','python'],default='gmp')
print(json.dumps(solve(**vars(p.parse_args())),separators=(',',':')))
