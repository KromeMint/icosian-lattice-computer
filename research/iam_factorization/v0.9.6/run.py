import argparse,json
from engine import solve
p=argparse.ArgumentParser()
p.add_argument('N',type=int)
p.add_argument('--lift-width',type=int,default=2**18)
p.add_argument('--fold-width',type=int,default=2**18)
p.add_argument('--max-gaps',type=int,default=2**36)
p.add_argument('--backend',choices=['python','gmp'],default='gmp')
p.add_argument('--max-arms',type=int,default=0)
a=p.parse_args()
print(json.dumps(solve(a.N,lift_width=a.lift_width,fold_width=a.fold_width,max_gaps=a.max_gaps,backend=a.backend,max_arms=a.max_arms),indent=2))
