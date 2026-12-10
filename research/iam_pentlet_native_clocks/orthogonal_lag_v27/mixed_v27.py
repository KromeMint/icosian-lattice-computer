#!/usr/bin/env python3
"""Finite live shared-vertex reservations; integrated V22 pool, V16 H6, V25 mobility."""
from predict_v22 import PredictPool, SUP, FUT, select, SEEDS, C, DEP, OUT, prev, tick, period, read_seat, V, INV, qm, relay, ZERO, pack, unpack, Limbs
from service_v14 import H, walk, inv
import mobility_v25 as mob
from concurrent_v26 import routes, execute
from collections import Counter
from random import Random
from math import ceil
import json,sys

# Historical V16 hop-first registration, original ROM numbering.
PORT_ROWS=((0,0,0,25,1,0,32),(0,1,12,27,1,30,86),(1,1,18,3,3,109,10),(1,3,5,21,1,24,69),(2,2,8,23,3,91,28),(2,0,2,18,1,31,85),(3,3,7,29,1,83,79),(3,2,9,25,1,70,99))
OFF=(0,22,2,29); old={j:i for i,j in inv.items()}; PORT={}
for s,d,p,q,h,a,b in PORT_ROWS:
    nodes=tuple(walk(old[a],H,k) for k in range(h+1))
    assert nodes[-1]==old[b] and walk(SEEDS[d],C,(p+OFF[d])%30)==nodes[0] and walk(SEEDS[s],C,(q+OFF[s])%30)==nodes[-1]
    PORT[s,d]=(p,q,nodes)

class LivePool(PredictPool):
    def __init__(self,plates):super().__init__(plates);self.active=plates;self.busy=set();self.protected=set();self.repair_owner=None;self.requester=None
    def transform(self,x,blocks,owners,consume,raw):
        retired={i for ids,o in consume for i in ids}
        assert not retired & self.busy
        for ids,o in consume:
            assert all(self.cells[i][0]==o and self.cells[i][1] is not None for i in ids)
        eligible=[120*p+y for p in range(self.active) for y in self.order[x] if 120*p+y not in self.busy and (self.requester==self.repair_owner or 120*p+y not in self.protected) and (self.cells[120*p+y] is None or 120*p+y in retired)]
        if len(eligible)<sum(blocks):return None
        out,score=select(eligible,retired,blocks,FUT[x]);selected={i for b in out for i in b}
        assert len(selected)==sum(blocks) and selected<=set(eligible)
        for i in retired:self.cells[i]=None
        for k,(ids,o) in enumerate(zip(out,owners)):
            for j,i in enumerate(ids):self.cells[i]=(o,raw[j] if k==0 else None)
        self.used+=sum(blocks)-len(retired);self.peak=max(self.peak,self.used);return out

# Each job owns a disjoint vertex set for its full lifetime. No unbounded event queue.
class Fabric:
    def __init__(self,p,lanes,serial):self.p=p;self.lanes=lanes;self.serial=serial;self.jobs=[];self.st=Counter()
    def launch(self,kind,nodes,now,duration,finish):
        nodes=set(nodes);assert duration>0
        if len(self.jobs)>=self.lanes or nodes & self.p.busy or (self.serial and self.jobs):
            self.st[kind+'_blocked']+=1;return False
        self.p.busy.update(nodes);self.jobs.append((now+duration,kind,nodes,finish));self.st[kind+'_launch']+=1;return True
    def advance(self,now):
        for job in self.jobs[:]:
            end,kind,nodes,finish=job
            if end!=now:continue
            self.jobs.remove(job);assert nodes<=self.p.busy;self.p.busy.difference_update(nodes);finish();self.st[kind+'_finish']+=1
    def audit(self):
        active=[n for _,_,n,_ in self.jobs];assert sum(map(len,active))==len(self.p.busy) and set().union(*active)==self.p.busy
        kinds={k for _,k,_,_ in self.jobs};self.st['peak_jobs']=max(self.st['peak_jobs'],len(active));self.st['peak_vertices']=max(self.st['peak_vertices'],len(self.p.busy))
        if len(kinds)>1:self.st['mixed_ticks']+=1
        if len(kinds)==3:self.st['triple_ticks']+=1
        if 'move' in kinds:self.st['move_ticks']+=1
        if 'data' in kinds and 'move' in kinds:self.st['data_move_ticks']+=1
        if 'ack' in kinds and 'move' in kinds:self.st['ack_move_ticks']+=1

# Directed data path between logical vertices, plus reserved source and receive blocks.
# Actual local frame operations are checked; access/placement wiring is abstract.
def run(seed,steps=40,width=16,loss=.2,plates=2,lanes=4,serial=False,limit=180000,guard=True,protect=True):
    rng=Random(seed);m=Limbs(28);p=LivePool(plates);f=Fabric(p,lanes,serial);st=f.st
    w=8;start=period(w)-17;heads=[tick((SEEDS[d],(1,0)),C,start,w) for d in range(4)];counts=[0]*4;records=[None]*120
    inj=[tuple(tuple(2*rng.randrange(-(1<<width),1<<width) for _ in range(2)) for _ in range(4)) for d in range(4)]
    ref=[(ZERO,)*4]
    for _ in range(steps):
        a=ref[-1];ref.append(tuple(tuple(tuple(a[d][j][k]+a[prev[d]][j][k]+inj[d][j][k] for k in range(2)) for j in range(4)) for d in range(4)))
    link_rng={(s,d,k):Random(seed*10000+s*100+d*10+k) for s,d in PORT for k in (0,1)}
    pending=set(); last_move=-100; moving_lanes=set(); repair=None
    def issue(s,tag,q,consume=()):
        x=tag[0];assert records[x] is None
        p.requester=s
        raw=pack(m,q);fr=pack(m,qm(V[x],q));owners=[(s,tag,k) for k in range(3)]
        b=p.transform(x,(len(raw),len(fr),len(fr)),owners,consume,raw)
        if b is None:return False
        records[x]=[s,tag,b,owners,[0,0]];return True
    for s in range(4):assert issue(s,heads[s],ZERO)
    for now in range(1,limit+1):
        f.advance(now)
        # Reclaim only once both reports have arrived and no path holds the sender block.
        for x,r in enumerate(records):
            if r is not None and r[4]==[3,3] and not set(r[2][0])&p.busy:
                p.free(r[2][0],r[3][0]);records[x]=None
        # Phase-gated per-seat ACKs (not V17 cumulative reports).
        for x,r in enumerate(records):
            if r is None:continue
            s,tag,b,o,state=r
            for k,d in enumerate(OUT[s]):
                key=(x,k);ph,q,nodes=PORT[s,d]
                if state[k]!=2 or key in pending or now%30!=ph:continue
                assert len(nodes)==len(set(nodes));h=len(nodes)-1
                # Serialize 7-bit seat and two 8-bit limbs of temporal state.
                a,c=tag[1];assert 0<=a<256 and 0<=c<256
                packet=x|(a<<7)|(c<<15);words=[(packet>>(8*j))&255 for j in range(3)]
                assert sum(z<<(8*j) for j,z in enumerate(words))==packet
                arrival=now+3+h;end=arrival+(q-arrival)%30
                def finish(r=r,k=k,key=key,s=s,d=d,tag=tag,packet=packet):
                    pending.remove(key);assert r[1]==tag and r[4][k]==2
                    assert (packet&127,((packet>>7)&255,(packet>>15)&255))==tag
                    if link_rng[s,d,1].random()<loss:st['ack_loss']+=1;return
                    r[4][k]=3;st['ack']+=1
                if f.launch('ack',nodes,now,end-now,finish):pending.add(key)
        # Data launches: reserve logical path and entire raw/receive block footprint.
        for x,r in enumerate(records):
            if r is None:continue
            s,tag,b,o,state=r
            for k,d in enumerate(OUT[s]):
                key=(x,k)
                if state[k]!=0 or key in pending:continue
                y=read_seat(s,d,x);base=set(b[0])|set(b[k+1]);path=None
                for candidate in routes(x,y,x,True):
                    if not (set(candidate)|base)&p.busy:path=candidate;break
                if path is None:st['data_blocked']+=1;continue
                digits=p.read(b[0],o[0]);duration=len(digits)*((len(path)-1)*33+1)
                # V25 exact per-slice transport, on the chosen path.
                def finish(r=r,k=k,key=key,s=s,d=d,x=x,y=y,path=path,digits=digits,duration=duration):
                    pending.remove(key);assert r[4][k]==0 and p.read(r[2][0],r[3][0])==digits
                    if link_rng[s,d,0].random()<loss:st['data_loss']+=1;return
                    for digit in digits:
                        out,*_=execute([(x,y,x,digit)],[(duration,[(0,path)])],8);assert out[0]==digit
                    raw=unpack(m,digits);p.write(r[2][k+1],r[3][k+1],pack(m,qm(V[x],raw)));r[4][k]=1;st['data']+=1
                if f.launch('data',set(path)|base,now,duration,finish):pending.add(key)
        # Compute and atomically transform unlocked cells, independent of unrelated flights.
        order=list(range(4));rng.shuffle(order);blocked=[]
        for d in order:
            if counts[d]>=steps:continue
            h=heads[d];rs=[];vals=[];retired=set()
            if {h[0],C[h[0]]}&p.busy:st['compute_port_blocked']+=1;continue
            for s in DEP[d]:
                x=read_seat(d,s,h[0]);r=records[x];k=OUT[s].index(d)
                if r is None or r[1]!=(x,h[1]) or r[4][k]!=1:break
                ids=r[2][k+1]
                if set(ids)&p.busy:st['compute_blocked']+=1;break
                retired.update(ids);frame=unpack(m,p.read(ids,r[3][k+1]));vals.append(qm(V[INV[h[0]]],relay(x,h[0],frame)));rs.append((r,k))
            if len(vals)!=2:continue
            nxt=tick(h,C,1,w);value=m.unpack(m.add(m.add(m.pack(vals[0]),m.pack(vals[1])),m.pack(inj[d])))
            if counts[d]+1<steps:
                if records[nxt[0]] is not None:continue
                if not issue(d,nxt,value,[(r[2][k+1],r[3][k+1]) for r,k in rs]):
                    st['pool_stall']+=1
                    support={120*j+z for j in range(plates) for z in p.order[nxt[0]]}
                    need=len(pack(m,value))+2*len(pack(m,qm(V[nxt[0]],value)))
                    # Distinguish actual fragmentation from temporarily locked free space.
                    if sum(p.cells[i] is None or i in retired for i in support)<need:blocked.append((d,support,retired,need))
                    continue
            else:
                for r,k in rs:p.free(r[2][k+1],r[3][k+1])
            for r,k in rs:r[4][k]=2
            counts[d]+=1;heads[d]=nxt;assert value==ref[counts[d]][d];st['commit']+=1
            if repair is not None and d==repair[0]:
                repair=None;p.protected=set();p.repair_owner=None;st['repair_commits']+=1
            if f.jobs:st['commit_during_flight']+=1
            if any(k=='move' for _,k,_,_ in f.jobs):st['commit_during_move']+=1
        # Real owner-preserving relocation: choose a blocked support, hold entire
        # path until modeled completion. Unrelated traffic continues. At most one
        # relocation per tick, bounded by total in-flight lanes.
        if protect and repair is None and blocked:
            repair=blocked[0];p.repair_owner=repair[0];p.protected=repair[1];st['repair_starts']+=1
        if protect and repair is not None:
            d,support,_,need=repair;h=heads[d];retired=set()
            for src in DEP[d]:
                x=read_seat(d,src,h[0]);r=records[x];k=OUT[src].index(d)
                assert r is not None and r[1]==(x,h[1]) and r[4][k]==1
                retired.update(r[2][k+1])
            blocked=[(d,support,retired,need)]
        if blocked and now-last_move>=1 and len(f.jobs)<lanes:
            for d,support,retired,need in blocked:
                if sum(p.cells[i] is None or i in retired for i in support)>=need:continue
                if guard and d in moving_lanes:continue
                options=[]
                for i in sorted(support-retired-p.busy):
                    cell=p.cells[i]
                    if cell is None or cell[1] is None:continue
                    owner,digits=cell;anchor=owner[1][0]
                    r=records[anchor];assert r is not None and r[3][owner[2]]==owner
                    block=owner[2];pos=r[2][block].index(i)
                    for plate in range(plates):
                        for z in p.order[anchor]:
                            j=120*plate+z
                            if j in support or j in p.busy or p.cells[j] is not None:continue
                            for path in routes(i,j,anchor,True):
                                if not set(path)&p.busy:
                                    options.append((len(path),i,j,path,r,block,pos,cell));break
                if not options:continue
                length,i,j,path,r,block,pos,cell=min(options,key=lambda a:a[:3]);duration=(length-1)*33+1
                def finish(i=i,j=j,path=path,r=r,block=block,pos=pos,cell=cell,duration=duration,d=d):
                    assert p.cells[i]==cell and p.cells[j] is None and r[2][block][pos]==i
                    owner,digits=cell;out,*_=execute([(i,j,owner[1][0],digits)],[(duration,[(0,path)])],8)
                    assert out[0]==digits and j%120 in SUP[owner[1][0]]
                    ids=list(r[2][block]);ids[pos]=j;blocks=list(r[2]);blocks[block]=tuple(ids);r[2]=tuple(blocks)
                    p.cells[j]=(owner,out[0]);p.cells[i]=None;st['move']+=1
                    if guard:moving_lanes.remove(d)
                if f.launch('move',path,now,duration,finish):
                    if guard:moving_lanes.add(d)
                    last_move=now;break
        p.check();f.audit();assert len(pending)<=lanes and len(f.jobs)<=lanes
        if counts==[steps]*4 and not any(records) and not f.jobs:
            assert p.used==0 and not pending and st['ack']==st['data']==8*steps and st['commit']==4*steps;break
    else:print('INCOMPLETE',seed,counts,p.used,dict(st),flush=True)
    result=dict(seed=seed,steps=steps,width=width,loss=loss,plates=plates,lanes=lanes,serial=serial,guard=guard,protect=protect,ticks=now,counts=counts,remaining=p.used,peak_cells=p.peak,**st)
    print('RESULT',json.dumps(result,sort_keys=True),flush=True);return result

if __name__=='__main__':
    for seed in map(int,sys.argv[1:] or ['2701']):run(seed,steps=40,width=16,loss=.2)
