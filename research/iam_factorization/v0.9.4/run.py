import argparse,json,sys
from engine import solve
if hasattr(sys,'set_int_max_str_digits'):sys.set_int_max_str_digits(0)
p=argparse.ArgumentParser()
p.add_argument('N',type=int)
p.add_argument('--max-width',type=int,default=4096)
p.add_argument('--max-gaps',type=int)
p.add_argument('--tile-rows',type=int)
p.add_argument('--max-family-checks',type=int,default=100000)
p.add_argument('--backend',choices=['python','gmp'],default='python')
p.add_argument('--cycles-cap',type=int,default=6)
p.add_argument('--base-atlas',type=int,default=200)
a=p.parse_args()
print(json.dumps(solve(a.N,max_width=a.max_width,max_gaps=a.max_gaps,tile_rows=a.tile_rows,
                       max_family_checks=a.max_family_checks,backend=a.backend,
                       cycles_cap=a.cycles_cap,base_atlas=a.base_atlas),indent=2))
