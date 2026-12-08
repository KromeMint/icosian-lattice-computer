"""Standalone JSON CLI; no SymPy, witness files, or old-build dependency."""
import argparse,json
from engine import solve
from golden import exact_bounded_rank,signature
p=argparse.ArgumentParser(description=__doc__)
p.add_argument("N",type=int)
p.add_argument("--max-width",type=int,default=4096)
p.add_argument("--max-gaps",type=int)
p.add_argument("--max-family-checks",type=int,default=100000)
p.add_argument("--backend",choices=("python","gmp"),default="python")
p.add_argument("--profile",action="store_true",help="Recover rank if N is proved prime by this run")
a=p.parse_args()
r=solve(a.N,max_width=a.max_width,max_gaps=a.max_gaps,max_family_checks=a.max_family_checks,backend=a.backend)
if a.profile and r["status"]=="PRIME":
    q=exact_bounded_rank(a.N,a.N+1,max_width=a.max_width)
    r["profile_search"]=q
    if q["status"]=="RANK":r["prime_family"]=signature(a.N,q["rank"])
print(json.dumps(r,indent=2))
