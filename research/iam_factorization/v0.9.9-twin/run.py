import argparse,json
from twin_engine import solve
p=argparse.ArgumentParser();p.add_argument('N',type=int)
for n,d in [('lift-width',256),('fold-width',64),('max-gaps',4096)]:p.add_argument('--'+n,type=int,default=d)
p.add_argument('--backend',choices=['python','gmp'],default='gmp')
print(json.dumps(solve(**vars(p.parse_args())),separators=(',',':')))
