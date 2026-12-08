"""Post-witness diagnostic replay, not a fresh blind trial.
The A audit predicted minimum gap 111671170301 on the 159-bit input.
Raise cap to the next power of two (2^37), retain lift width,
and allow near-square fold geometry. No witness passed to solver."""
from benchmark_wall import pub,test
pub['tier_C']=dict(lift_width=2**19,fold_width=2**19,max_gaps=2**37,timeout_s=120,as_gib=3)
case=next(c for c in pub['samples'] if c['id']=='rough160_0')
test(case,'C')
