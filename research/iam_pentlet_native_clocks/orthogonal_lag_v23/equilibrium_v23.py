#!/usr/bin/env python3
"""Pressure-aware tie-breaking within V22's optimal placement categories."""
import predict_v22 as v
from collections import Counter
from time import perf_counter

BASE_SELECT=v.select

def pressure_select(eligible,retired,blocks,targets,rank):
    a,b=targets;groups=[[],[],[],[]]
    for i in sorted(eligible,key=rank):
        groups[(i%120 in a)+2*(i%120 in b)].append(i)
    r1=groups[1][:blocks[1]];r2=groups[2][:blocks[2]]
    shared=groups[3];k=min(blocks[1]-len(r1),len(shared));r1+=shared[:k]
    r2+=shared[k:k+blocks[2]-len(r2)]
    score=len(r1)+len(r2)
    left=sorted(set(eligible)-set(r1)-set(r2),key=rank)
    n1=blocks[1]-len(r1);n2=blocks[2]-len(r2)
    r1+=left[:n1];r2+=left[n1:n1+n2]
    return tuple(map(tuple,(left[n1+n2:n1+n2+blocks[0]],r1,r2))),score

class Equilibrium(v.PredictPool):
    def transform(self,x,blocks,owners,consume,raw):
        # Retiring cells count as free in the prospective transaction state.
        retired={i for ids,_ in consume for i in ids}
        free=Counter(i%120 for i,c in enumerate(self.cells[:120*self.active]) if c is None or i in retired)
        vacancy={y:sum(free[z] for z in v.SUP[y]) for y in self.order[x]}
        def choose(eligible,old,blocks,targets):
            rank=lambda i:(i not in old,-vacancy[i%120],i)
            return pressure_select(eligible,old,blocks,targets,rank)
        v.select=choose
        try:return super().transform(x,blocks,owners,consume,raw)
        finally:v.select=BASE_SELECT

# Use unchanged V22 run function in a separate namespace.
src=v.src.replace('p=PredictPool(plates) if reuse==2','p=Equilibrium(plates) if reuse==3 else PredictPool(plates) if reuse==2')
ns=dict(v.__dict__,Equilibrium=Equilibrium)
exec(src,ns)
run=ns['run']

def main():
    t=perf_counter()
    cases=[(128,.2,100,seed,2,0,0) for seed in range(202,212)]
    cases += [(16,0,100,201,4,0,300),(128,.2,100,202,12,300,600),(521,.35,80,203,7,0,600),(2048,.5,40,204,20,0,0),(2048,.5,40,204,50,300,600),(16,.35,100,205,2,0,300,False,True)]
    for args in cases:
        for mode in (2,3):run(*args,reuse=mode,limit=3000)
    for seed in range(301,307):
        for mode in (2,3):run(128,.35,150,seed,2,0,0,reuse=mode,limit=2500)
    print('elapsed',round(perf_counter()-t,3),flush=True)
if __name__=='__main__':main()
