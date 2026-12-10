#!/usr/bin/env python3
"""Bounded round-robin repair leases on the V27 live fabric."""
import inspect
import mixed_v27 as v

class Lease:
    def __init__(self,span):
        assert span>=30 and span%30==0
        self.span=span;self.cursor=0;self.owner=None;self.start=0;self.end=0
    def grant(self,now,requests):
        assert self.owner is None and requests
        d=min(requests,key=lambda d:(d-self.cursor)%4)
        self.owner=d;self.cursor=(d+1)%4;self.start=now;self.end=now+self.span
        return d
    def release(self,now):
        assert self.owner is not None and self.start<=now<=self.end
        age=now-self.start;self.owner=None;return age
    def permits(self,now,duration):
        return self.owner is not None and now+duration<=self.end

src=inspect.getsource(v.run)
def patch(old,new):
    global src
    assert src.count(old)==1,old
    src=src.replace(old,new)
patch('protect=True):','protect=True,lease_ticks=360):')
patch('moving_lanes=set(); repair=None','moving_lanes=set(); repair=None; lease=Lease(lease_ticks) if lease_ticks else None')
patch('        f.advance(now)\n','''        f.advance(now)
        if lease and repair is not None and now==lease.end:
            assert not moving_lanes and not any(k=='move' for _,k,_,_ in f.jobs)
            st['lease_max_age']=max(st['lease_max_age'],lease.release(now))
            st['lease_expired']+=1;repair=None;p.protected=set();p.repair_owner=None
''')
patch("                repair=None;p.protected=set();p.repair_owner=None;st['repair_commits']+=1","""                if lease:st['lease_max_age']=max(st['lease_max_age'],lease.release(now))
                repair=None;p.protected=set();p.repair_owner=None;st['repair_commits']+=1""")
patch("        if protect and repair is None and blocked:\n            repair=blocked[0];p.repair_owner=repair[0];p.protected=repair[1];st['repair_starts']+=1", """        if protect and repair is None and blocked and (not lease or not moving_lanes):
            if lease:
                d=lease.grant(now,{b[0] for b in blocked});repair=next(b for b in blocked if b[0]==d)
                st['lease_lane_'+str(d)]+=1
            else:repair=blocked[0]
            p.repair_owner=repair[0];p.protected=repair[1];st['repair_starts']+=1
        if lease and protect and repair is None:blocked=[]""")
patch('                def finish(i=i,j=j,path=path,r=r,block=block,pos=pos,cell=cell,duration=duration,d=d):','''                if lease and protect and not lease.permits(now,duration):st['lease_tail_block']+=1;continue
                def finish(i=i,j=j,path=path,r=r,block=block,pos=pos,cell=cell,duration=duration,d=d):''')
patch('        p.check();f.audit();','''        if lease and protect:
            assert (repair is None)==(lease.owner is None)
            if repair is not None:assert lease.owner==repair[0] and now<lease.end and p.repair_owner==lease.owner
        p.check();f.audit();''')
patch('protect=protect,ticks=now','protect=protect,lease_ticks=lease_ticks,ticks=now')
ns=dict(v.__dict__,Lease=Lease);exec(src,ns);run=ns['run']

def controls():
    # Exhaust all nonempty fixed contender sets and initial cursors.
    n=0
    for mask in range(1,16):
        req={d for d in range(4) if mask>>d&1}
        for cursor in range(4):
            l=Lease(120);l.cursor=cursor;seen=[]
            for i in range(len(req)):
                t=i*120;seen.append(l.grant(t,req));assert l.permits(t,100) and not l.permits(t+21,100)
                assert l.release(t+120)==120
            assert len(set(seen))==len(req) and set(seen)==req;n+=1
    # Persistent contender with arbitrary other request masks: never wait over four grants.
    from itertools import product
    count=0
    for cursor in range(4):
        for persistent in range(4):
            for masks in product(range(16),repeat=3):
                l=Lease(120);l.cursor=cursor
                for i,mask in enumerate(masks+(15,)):
                    req={d for d in range(4) if mask>>d&1}|{persistent}
                    d=l.grant(i*120,req);l.release((i+1)*120)
                    if d==persistent:break
                else:raise AssertionError('starved')
                count+=1
    print('CONTROLS',n,'fixed contender sets',count,'variable contender sequences',flush=True)

if __name__=='__main__':
    import sys
    if sys.argv[1:]==['controls']:controls()
    else:
        seed=int(sys.argv[1]);span=int(sys.argv[2]);steps=int(sys.argv[3]) if len(sys.argv)>3 else 20
        run(seed,steps,128,.2,1,4,False,60000,lease_ticks=span)
