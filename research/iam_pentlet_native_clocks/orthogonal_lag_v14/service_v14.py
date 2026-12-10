#!/usr/bin/env python3
"""Historical H6 geometry + generic readiness level-report experiment."""
import json
from pathlib import Path
from native_lag_v13 import *
from native_lag_v2 import V, index, E, qm, order, orbits
R=json.loads(Path(__file__).with_name('registration.json').read_text())
p=[ord(x)-67 for x in R['packed']]
old=[tuple(tuple(p[i+j:i+j+2]) for j in range(0,8,2)) for i in range(0,960,8)]
assert set(old)==set(V)
rom=R['rom']; cv=[index[q] for q in old]; inv={n:i for i,n in enumerate(cv)}
def mapped(name):return [cv[rom[name][inv[i]]] for i in range(120)]
H=mapped('g6'); G=mapped('g5'); C0=mapped('tick')
g5,g6=V[G[E]],V[H[E]]
assert order(g5)==5 and order(g6)==6
for x,q in enumerate(V):
    assert qm(g6,q)==V[H[x]] and qm(g5,q)==V[G[x]] and qm(qm(g5,q),g6)==V[C0[x]]
def walk(x,m,n):
    for _ in range(n):x=m[x]
    return x
loops=orbits(range(120),lambda x:C0[x]); fibers=orbits(range(120),lambda x:H[x]);assert sorted(map(len,loops))==[30]*4
# Use historical orbit ordering by minimum original ROM ID.
loops.sort(key=lambda l:min(inv[x] for x in l));fibers.sort(key=lambda l:min(inv[x] for x in l))
assert all(walk(x,H,3)==walk(x,C0,15) for x in range(120))
# In-place registration only in this process, no previous files modified.
C[:]=C0; SEEDS[:]=[min(l,key=lambda x:inv[x]) for l in loops]
lane={x:i for i,l in enumerate(loops) for x in l}
ring=(0,1,3,2)
prev={ring[i]:ring[i-1] for i in range(4)}
nxt={v:k for k,v in prev.items()}
DEP=tuple((d,prev[d]) for d in range(4)); OUT=tuple((s,nxt[s]) for s in range(4))
import probe_v12
probe_v12.DEP=DEP
links=[(s,d) for s in range(4) for d in OUT[s]]
options={}
for s,d in links:
    opts=[]
    for fi,f in enumerate(fibers):
        for a in f:
            if lane[a]!=d:continue
            for h in range(1,6):
                b=walk(a,H,h)
                if lane[b]==s:opts.append((h,fi,a,b))
    by_fiber={}
    for opt in sorted(opts):by_fiber.setdefault(opt[1],opt)
    options[s,d]=sorted(by_fiber.values())
# Distinct fibers, minimal sum of forward H6 hops, simple exhaustive branch and bound.
best=None
def assign(i,used,route,total):
    global best
    if best is not None and total+sum(options[k][0][0] for k in links[i:])>=best[0]:return
    if i==len(links):best=(total,route.copy());return
    k=links[i]
    for h,f,a,b in options[k]:
        if f not in used:route[k]=(h,f,a,b);assign(i+1,used|{f},route,total+h)
assign(0,set(),{},0);assert best
print('exact registered vertex checks 120; incidence',Counter(tuple(sorted((len(set(f)&set(l)) for l in loops),reverse=True)) for f in fibers))
print('service routes (source,receiver): (hops,fiber,receiver node,source node), original 0-based nodes')
for k,(h,f,a,b) in best[1].items():print(k,(h,f,inv[a],inv[b]))
print('total directed hops',best[0],'distinct fibers',len({v[1] for v in best[1].values()}))

# Separate service report simulation: same coupled recurrence, independent link
# loss/duplicates. A local six-state service phase launches periodic level reports
# without queries; forward delay includes registered fiber hop count.
def run(width,loss,mode,zero=False,steps=60,blackout=300):
    rng=Random(14000+width+int(loss*100)+zero); w=8; start=period(w)-17
    rx=[Receiver(d,w,start) for d in range(4)]
    tx={k:Sender(k[0],w,start) for k in links}
    base={k:tick((SEEDS[k[0]],(1,0)),C,start,w) for k in links}
    inj=[ZERO if zero else tuple((2*rng.getrandbits(width),-2*rng.getrandbits(width)) for _ in range(4)) for d in range(4)]
    ref=[(ZERO,)*4]
    for _ in range(steps):
        p=ref[-1];ref.append(tuple(QA(QA(p[d],p[prev[d]]),inj[d]) for d in range(4)))
    counts=[0]*4;events=[];seq=now=0;stats=Counter();peak=0
    sent_at={k:[-100]*120 for k in links}
    def ev(t,kind,s,d,tag=None,v=None):
        nonlocal seq
        seq+=1;heappush(events,(t,seq,kind,s,d,tag,v))
    def packet(kind,s,d,tag,v=None):
        stats[kind]+=1
        if kind=='report' and now<blackout:return
        if rng.random()<loss:return
        delay=rng.randint(1,8)+(best[1][s,d][0] if kind=='report' and mode=='fiber' else 0)
        ev(now+delay,kind,s,d,tag,v)
        if rng.randrange(4)==0:ev(now+delay+rng.randint(1,8),kind,s,d,tag,v)
    def send(s,d,tag):
        q=tx[s,d];assert q.owns(tag);v=q.pending[tag[0]]
        a=tag[0];b=read_seat(s,d,a);r=min(candidates([(a,b)],'bank')[0]);assert route(a,b,r,v,'bank')==v
        packet('data',s,d,tag,v);sent_at[s,d][a]=now
    def issue(s,tag,v):
        for d in OUT[s]:tx[s,d].issue(tag,v);send(s,d,tag)
    def report(s,d):
        b=rx[d];h=b.box.head(s);mask=0;t=h
        for j in range(30):
            if b.box.slots[t[0]] is not None:mask|=1<<j
            t=tick(t,C,1,w)
        packet('report',s,d,h,mask)
    for s in range(4):issue(s,tick((SEEDS[s],(1,0)),C,start,w),ZERO)
    for s,d in links:ev(24,'service',s,d)
    while events:
        now,_,kind,s,d,tag,v=heappop(events);assert now<50000
        q=tx[s,d];b=rx[d]
        if kind=='service':
            if mode=='fiber':report(s,d)
            elif any(p is not None for p in q.pending):packet('query',s,d,base[s,d])
            # Global termination is only a test harness stop; no sender gating in fiber mode.
            if counts!=[steps]*4 or any(any(p is not None for p in z.pending) for z in tx.values()):ev(now+24,'service',s,d)
        elif kind=='query':report(s,d)
        elif kind=='report':
            h,valid,n=release(q,base[s,d],tag,w)
            if valid:
                base[s,d]=h;stats['released']+=n;tags,_=prefix(q,h,w)
                for j,t in enumerate(tags):
                    if not (v>>j)&1 and now-sent_at[s,d][t[0]]>=40:send(s,d,t)
            else:stats['stale_report']+=1
        else:
            status=b.receive(s,tag,v);assert status in ('accepted','duplicate','stale','ack_replay'),status
            stats['accepted']+=status=='accepted'
        for d,b in enumerate(rx):
            while counts[d]<steps and b.box.ready():
                out=tick(b.box.expected,C,1,w)
                if counts[d]+1<steps and not all(tx[d,e].free(out) for e in OUT[d]):break
                tags,vals,new=b.consume();assert new==out
                value=QA(QA(vals[0],vals[1]),inj[d]);counts[d]+=1;assert value==ref[counts[d]][d]
                if counts[d]<steps:issue(d,out,value)
        peak=max(peak,max(sum(p is not None for p in z.pending) for z in tx.values()));assert peak<=30
    assert counts==[steps]*4 and all(not b.box.occupancy() for b in rx)
    assert stats['released']==stats['accepted']==8*steps
    assert all(not any(p is not None for p in z.pending) for z in tx.values())
    print(width,loss,zero,mode,'commits',sum(counts),'data',stats['data'],'query',stats['query'],'report',stats['report'],'peak',peak,'ticks',now,'released',stats['released'],flush=True)
if __name__=='__main__':
    for width,loss,zero in ((127,0,False),(521,.2,False),(2048,.35,False),(16,.35,True)):
        for mode in ('query','fiber'):run(width,loss,mode,zero)
