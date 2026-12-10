#!/usr/bin/env python3
"""Select distinct registered service fibers by phase latency, not just hop count."""
from phase_v15 import *

def optimize(bus=8):
    duration=ceil(FRAME/bus)
    phases={x:i for l,s in zip(loops,SEEDS) for i in range(30) for x in [walk(s,C,i)]}
    opts={}
    def cost(p,q,h):
        # Deterministic transport including all eight possible extra delay values.
        return sum(next_phase(p+duration+h+j,q)-p for j in range(1,9))
    for s,d in links:
        by={}
        for f,vs in enumerate(fibers):
            for a in vs:
                if lane[a]!=d:continue
                for h in range(1,6):
                    b=walk(a,H,h)
                    if lane[b]!=s:continue
                    p,q=phases[a],phases[b]
                    val=(cost(p,q,h),h,p,q,f,a,b)
                    if f not in by or val<by[f]:by[f]=val
        opts[s,d]=sorted(by.values())
    keys=sorted(links,key=lambda k:len(opts[k])); best_cost=None; result=None
    lower=[sum(opts[k][0][0] for k in keys[i:]) for i in range(9)]
    def search(i,used,chosen,total):
        nonlocal best_cost,result
        if best_cost is not None and total+lower[i]>=best_cost:return
        if i==len(keys):best_cost=total;result=chosen.copy();return
        k=keys[i]
        for v in opts[k]:
            if v[4] in used:continue
            chosen[k]=v;search(i+1,used|{v[4]},chosen,total+v[0])
    search(0,set(),{},0); assert result is not None
    old_cost=sum(cost(p,q,h) for p,q,h,f,a,b in PORT.values())
    print('bus',bus,'baseline latency sum over 64 cases',old_cost,'optimal',best_cost,'mean',old_cost/64,best_cost/64)
    print('hops baseline',sum(v[2] for v in PORT.values()),'optimized',sum(v[1] for v in result.values()))
    for k in links:
        c,h,p,q,f,a,b=result[k]; print(k,'fiber',f,'nodes',inv[a],inv[b],'phases',p,q,'hops',h,'mean latency',c/8)
    return {k:(p,q,h,f,a,b) for k,(c,h,p,q,f,a,b) in result.items()}

if __name__=='__main__':
    p=optimize(8)
    PORT.update(p)
    for width,loss,zero in ((127,0,False),(521,.2,False),(2048,.35,False),(16,.35,True)):
        run(width,loss,'periodic',zero)
