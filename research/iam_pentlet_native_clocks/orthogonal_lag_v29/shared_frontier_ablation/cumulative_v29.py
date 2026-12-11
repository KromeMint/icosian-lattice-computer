#!/usr/bin/env python3
"""Cumulative phase-gated service snapshots on the V28 live fabric."""
import lease_v28 as v
from collections import Counter

def encode(head,mask,bits):
    x,(a,b)=head
    assert 0<=x<120 and 0<=a<256 and 0<=b<256 and 0<=mask<1<<30
    assert bits in (23,53) and (bits==53 or mask==0)
    n=x|(a<<7)|(b<<15)|(mask<<23)
    return tuple((n>>i)&255 for i in range(0,bits,8))

def decode(words,bits):
    assert len(words)==(bits+7)//8 and all(0<=x<256 for x in words)
    n=sum(x<<(8*i) for i,x in enumerate(words));assert n<1<<bits and (n&127)<120
    return (n&127,((n>>7)&255,(n>>15)&255)),n>>23

def prefix(base,head,records,s,k,w):
    """Validate a complete live consumed prefix before changing any credit."""
    t=base;out=[]
    while t!=head and len(out)<30:
        r=records[t[0]]
        if r is None or r[0]!=s or r[1]!=t or r[4][k]!=2:return None
        out.append(r);t=v.v.tick(t,v.v.C,1,w)
    return out if t==head else None

src=v.src.replace('lease_ticks=360):','lease_ticks=360,report_bits=53,blackout=0):')
src=src.replace('    for s in range(4):assert issue(s,heads[s],ZERO)','''    for s in range(4):assert issue(s,heads[s],ZERO)
    report_base={(s,d):heads[s] for s,d in PORT};ack_pending=set()
    assert report_bits in (0,23,53)''')
a=src.index('        # Phase-gated per-seat ACKs');b=src.index('        # Data launches:',a)
old=src[a:b].replace("                    if link_rng[s,d,1].random()<loss:st['ack_loss']+=1;return", "                    if now<blackout:st['ack_blackout']+=1;return\n                    if link_rng[s,d,1].random()<loss:st['ack_loss']+=1;return")
# Count actual words and reserved vertex-ticks for both modes.
old=old.replace("if f.launch('ack',nodes,now,end-now,finish):pending.add(key)","if f.launch('ack',nodes,now,end-now,finish):\n                    pending.add(key);st['service_words']+=3;st['service_vertex_ticks']+=len(nodes)*(end-now)")
new='''        # A single immutable snapshot per directed link, at the H6 ingress phase.
        for (s,d),(ph,q,nodes) in PORT.items():
            key=s,d
            if now%30!=ph or key in ack_pending:continue
            k=OUT[s].index(d);head=(read_seat(d,s,heads[d][0]),heads[d][1])
            if head==report_base[key]:continue
            snapshot=prefix(report_base[key],head,records,s,k,w);assert snapshot is not None and snapshot
            mask=0;t=head
            if report_bits==53:
                for j in range(30):
                    r=records[t[0]]
                    if r is not None and r[1]==t and r[4][k]==1:mask|=1<<j
                    t=tick(t,C,1,w)
            words=encode(head,mask,report_bits);assert decode(words,report_bits)==(head,mask)
            arrival=now+len(words)+len(nodes)-1;end=arrival+(q-arrival)%30
            def finish(key=key,s=s,d=d,k=k,words=words):
                ack_pending.remove(key)
                if now<blackout:st['ack_blackout']+=1;return
                if link_rng[s,d,1].random()<loss:st['ack_loss']+=1;return
                head,mask=decode(words,report_bits)
                batch=prefix(report_base[key],head,records,s,k,w);assert batch is not None and batch
                for r in batch:r[4][k]=3
                report_base[key]=head;st['ack']+=len(batch);st['report_success']+=1
                st['coalesced_credits']+=len(batch)-1;st['max_report_credit']=max(st['max_report_credit'],len(batch))
            if f.launch('ack',nodes,now,end-now,finish):
                ack_pending.add(key);st['service_words']+=len(words);st['service_vertex_ticks']+=len(nodes)*(end-now)
'''
src=src[:a]+'        if report_bits==0:\n'+''.join('    '+line if line.strip() else line for line in old.splitlines(True))+'        else:\n'+''.join('    '+line if line.strip() else line for line in new.splitlines(True))+src[b:]
src=src.replace('assert len(pending)<=lanes and len(f.jobs)<=lanes','assert len(pending)+len(ack_pending)<=lanes and len(f.jobs)<=lanes;st[\'peak_reports\']=max(st[\'peak_reports\'],len(ack_pending))')
src=src.replace('assert p.used==0 and not pending','assert p.used==0 and not pending and not ack_pending')
src=src.replace('lease_ticks=lease_ticks,ticks=now','lease_ticks=lease_ticks,report_bits=report_bits,blackout=blackout,ticks=now')
ns=dict(v.ns,encode=encode,decode=decode,prefix=prefix);exec(src,ns);run=ns['run']

def controls():
    from random import Random
    rng=Random(29029);n=0;w=8
    for s in range(4):
        for offset in (0,17,29,30,1900,1919):
            start=v.v.tick((v.v.SEEDS[s],(1,0)),v.v.C,offset,w)
            for length in range(31):
                records=[None]*120;t=start
                for _ in range(length):
                    records[t[0]]=[s,t,None,None,[2,2]];t=v.v.tick(t,v.v.C,1,w)
                for k in (0,1):
                    for bits in (23,53):
                        mask=rng.getrandbits(30) if bits==53 else 0
                        head,m=decode(encode(t,mask,bits),bits);assert head==t and m==mask
                        batch=prefix(start,head,records,s,k,w);assert len(batch)==length
                        if length:
                            records[start[0]][4][k]=1;assert prefix(start,head,records,s,k,w) is None
                            records[start[0]][4][k]=2
                        assert prefix(start,v.v.tick(t,v.v.C,1,w),records,s,k,w) is None
                        n+=1
    print('CONTROLS',n,'exact report/prefix checks',flush=True)

if __name__=='__main__':
    import sys
    if sys.argv[1:]==['controls']:controls()
    else:
        seed,bits,steps,width,plates,blackout=map(int,sys.argv[1:7]);loss=float(sys.argv[7])
        run(seed,steps,width,loss,plates,4,False,120000,lease_ticks=360,report_bits=bits,blackout=blackout)
