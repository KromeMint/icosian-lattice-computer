#!/usr/bin/env python3
"""Compare scarcity-aware neighborhood impact with V22 and V23."""
import equilibrium_v23 as e
import predict_v22 as v
from collections import Counter
from time import perf_counter

class Scarcity(v.PredictPool):
    def transform(self,x,blocks,owners,consume,raw):
        retired={i for ids,_ in consume for i in ids}
        free=Counter(i%120 for i,c in enumerate(self.cells[:120*self.active]) if c is None or i in retired)
        vacancy=[sum(free[z] for z in v.SUP[y]) for y in range(120)]
        # A selected vertex removes one vacancy from every support containing it.
        # Rank by worst affected vacancy, then next-worst, etc.; no weight tuning.
        impact={y:tuple(sorted(vacancy[z] for z in v.SUP[y])) for y in self.order[x]}
        def choose(eligible,old,blocks,targets):
            rank=lambda i:(i not in old,tuple(-n for n in impact[i%120]),i)
            return e.pressure_select(eligible,old,blocks,targets,rank)
        v.select=choose
        try:return super().transform(x,blocks,owners,consume,raw)
        finally:v.select=e.BASE_SELECT

src=e.src.replace('p=Equilibrium(plates) if reuse==3','p=Scarcity(plates) if reuse==4 else Equilibrium(plates) if reuse==3')
ns=dict(e.ns,Scarcity=Scarcity)
exec(src,ns)
run=ns['run']

if __name__=='__main__':
    t=perf_counter()
    for seed in range(301,307):run(128,.35,150,seed,2,0,0,reuse=4,limit=2500)
    for seed in range(202,212):run(128,.2,100,seed,2,0,0,reuse=4,limit=3000)
    print('elapsed',round(perf_counter()-t,3),flush=True)
