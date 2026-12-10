#!/usr/bin/env python3
"""Exact orbit decomposition; not a recovered historical service-fiber ROM."""
from probe_v12 import SEEDS,C
from native_lag_v5 import move

seen=set()
for seed in SEEDS:
    for p in range(5):
        fiber={move(seed,C,p+5*k) for k in range(6)}
        assert len(fiber)==6 and not seen&fiber
        assert all(move(x,C,5) in fiber for x in fiber)
        seen|=fiber
assert len(seen)==120
# Transpose 30 relative occupancy bits into five sextets; all basis bits tested.
for j in range(30):
    words=[sum(((1<<j)>>(p+5*k)&1)<<k for k in range(6)) for p in range(5)]
    assert sum(((words[p]>>k)&1)<<(p+5*k) for p in range(5) for k in range(6))==1<<j
print('20 disjoint C^5 cycles, 6 seats each; 30/30 occupancy basis bits reconstructed')
