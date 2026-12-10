#!/usr/bin/env python3
"""Use bounded limb kernels inside the V17 closed-loop benchmark; host adapters remain."""
from coalesce_v17 import v,perf_counter
from precision_v18 import Limbs,U

if __name__=='__main__':
    assert max(sum(abs(a)+abs(b) for a,b in g) for g in U)==4
    assert max(sum(abs(b)+abs(a+b) for a,b in g) for g in U)==4
    print('unit numerator row absolute coefficient sums <= 4, all',len(U),'units')
    v.OFFSETS,ports=v.optimize(8,True);v.PORT.clear();v.PORT.update(ports)
    for width,loss,steps,seed in ((16,0,40,1801),(128,.2,40,1802),(521,.35,40,1803)):
        m=Limbs(28,24)
        v.QA=lambda a,b:m.unpack(m.add(m.pack(a),m.pack(b)))
        v.route=m.transport
        t=perf_counter();ticks,peak,stats,bits=v.run(width,loss,'periodic',False,steps,300,8,seed)
        print('integrated',width,loss,'commits',4*steps,'released',stats['released'],'routes',stats['data'],'ticks',ticks,'limb_peak',m.peak,'cap',m.cap,'wall_s',round(perf_counter()-t,3),flush=True)
