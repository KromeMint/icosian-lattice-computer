import argparse,json
from engine import solve
p=argparse.ArgumentParser()
p.add_argument('N',type=int)
p.add_argument('--lift',choices=['identity','clock30','prime200'],default='clock30')
p.add_argument('--max-width',type=int,default=4096)
p.add_argument('--max-gaps',type=int)
p.add_argument('--tile-rows',type=int)
p.add_argument('--max-family-checks',type=int,default=100000)
p.add_argument('--backend',choices=['python','gmp'],default='python')
a=p.parse_args()
print(json.dumps(solve(a.N,lift=a.lift,max_width=a.max_width,max_gaps=a.max_gaps,tile_rows=a.tile_rows,
                       max_family_checks=a.max_family_checks,backend=a.backend),indent=2))
