#!/usr/bin/env python3
"""V29: cumulative H6 receiver head on V28's bounded live fabric."""
import lease_v28 as v
from collections import Counter


def checked_prefix(records, s, d, base, head, C, tick, w):
    """Validate the entire prefix before changing any credit; maximum 30 seats."""
    k=v.v.OUT[s].index(d)
    tags=[];t=base
    for _ in range(31):
        if t==head:return tags
        if len(tags)==30:return None
        r=records[t[0]]
        if r is None or r[0]!=s or r[1]!=t or r[4][k]!=2:return None
        tags.append(r);t=tick(t,C,1,w)
    raise AssertionError('unreachable')


def encode_report(head,mask=None):
    x,(a,b)=head
    assert 0<=x<120 and 0<=a<256 and 0<=b<256
    n=x|(a<<7)|(b<<15);bits=23
    if mask is not None:
        assert 0<=mask<1<<30
        n|=mask<<23;bits=53
    words=tuple((n>>i)&255 for i in range(0,bits,8))
    z=sum(q<<(8*j) for j,q in enumerate(words));assert z==n
    return (z&127,((z>>7)&255,(z>>15)&255)),(z>>23 if mask is not None else None),len(words)


src=v.src
assert src.count('lease_ticks=360):')==1
src=src.replace('lease_ticks=360):','lease_ticks=360,report_mode="head",refresh=360,blackout=0,adaptive=False):')
needle='    for s in range(4):assert issue(s,heads[s],ZERO)'
assert src.count(needle)==1
src=src.replace(needle,'''    assert report_mode in ('head','mask') and refresh>=30
    confirmed={(s,d):heads[s] for s,d in PORT}
    last_report={k:None for k in PORT};last_sent={k:-refresh for k in PORT};repeats={k:0 for k in PORT};report_pending=set()
'''+needle)
a=src.index('        # Phase-gated per-seat ACKs');b=src.index('        # Data launches:',a)
src=src[:a]+'''        # A receiver advertises its own causal head; no sender feedback required.
        # One in-flight report per registered link; no duplicate/reordered reports.
        # Stop only at the harness's global drain condition, not a wire-level signal.
        for (s,d),(ph,q,nodes) in PORT.items():
            link=(s,d)
            if not counts[d] or now%30!=ph or link in report_pending:continue
            if counts==[steps]*4 and not any(records):continue
            head=(read_seat(d,s,heads[d][0]),heads[d][1])
            gap=min(refresh,30*(1<<min(repeats[link],8))) if adaptive else refresh
            if head==last_report[link] and now-last_sent[link]<gap:continue
            mask=None
            if report_mode=='mask':
                mask=0;t=head;k=OUT[s].index(d)
                for j in range(30):
                    r=records[t[0]]
                    if r is not None and r[1]==t and r[4][k]==1:mask|=1<<j
                    t=tick(t,C,1,w)
            decoded,observed_mask,words=encode_report(head,mask);assert decoded==head and observed_mask==mask
            h=len(nodes)-1;arrival=now+words+h;end=arrival+(q-arrival)%30
            def finish(link=link,s=s,d=d,head=decoded,words=words,mask=observed_mask):
                report_pending.remove(link)
                if now<blackout or link_rng[s,d,1].random()<loss:st['ack_loss']+=1;return
                prefix=checked_prefix(records,s,d,confirmed[link],head,C,tick,w)
                if prefix is None:st['invalid_report']+=1;raise AssertionError('invalid live cumulative head')
                k=OUT[s].index(d)
                for r in prefix:r[4][k]=3
                confirmed[link]=head;st['ack']+=len(prefix)
                st['report_ok']+=1;st['empty_reports']+=not prefix
                st['max_batch']=max(st['max_batch'],len(prefix))
                if mask is not None:st['observed_mask_bits']+=mask.bit_count()
            if f.launch('ack',nodes,now,end-now,finish):
                report_pending.add(link);repeats[link]=repeats[link]+1 if head==last_report[link] else 0
                last_report[link]=head;last_sent[link]=now
                st['report_words']+=words;st['report_busy_ticks']+=end-now
'''+src[b:]
src=src.replace('assert len(pending)<=lanes and len(f.jobs)<=lanes','assert len(pending)+len(report_pending)<=lanes and len(f.jobs)<=lanes')
src=src.replace('assert p.used==0 and not pending and st[\'ack\']','assert p.used==0 and not pending and not report_pending and st[\'ack\']')
src=src.replace('protect=protect,lease_ticks=lease_ticks,ticks=now','protect=protect,lease_ticks=lease_ticks,report_mode=report_mode,refresh=refresh,blackout=blackout,adaptive=adaptive,ticks=now')
ns=dict(v.ns,checked_prefix=checked_prefix,encode_report=encode_report);exec(src,ns);run=ns['run']


def controls():
    # Exhaust all prefix lengths, including full 30-seat window, around phase wrap.
    C=v.v.C;tick=v.v.tick;period=v.v.period;w=8;checks=0
    for s,d in v.v.PORT:
        k=v.v.OUT[s].index(d)
        for start in (0,period(w)-31,period(w)-17,period(w)-1):
            base=tick((v.v.SEEDS[s],(1,0)),C,start,w)
            for n in range(31):
                records=[None]*120;t=base
                for _ in range(n):
                    r=[s,t,None,None,[2,2]];records[t[0]]=r;t=tick(t,C,1,w)
                target=t
                assert len(checked_prefix(records,s,d,base,target,C,tick,w))==n
                assert encode_report(target)[0]==target
                for mask in (0,1,(1<<30)-1):assert encode_report(target,mask)[:2]==(target,mask)
                # Replay behind the frontier, one step beyond the issued prefix,
                # or a false head with wrong radial tag must be rejected.
                for invalid in (tick(base,C,period(w)-1,w),tick(target,C,1,w),(target[0],((target[1][0]+1)%256,target[1][1]))):
                    assert checked_prefix(records,s,d,base,invalid,C,tick,w) is None
                if n:
                    records[base[0]][4][k]=1
                    assert checked_prefix(records,s,d,base,target,C,tick,w) is None
                checks+=1
    print('CONTROLS',checks,'prefix/window cases',flush=True)

if __name__=='__main__':
    import sys
    if sys.argv[1:]==['controls']:controls()
    else:
        seed=int(sys.argv[1]);mode=sys.argv[2];refresh=int(sys.argv[3]);steps=int(sys.argv[4]) if len(sys.argv)>4 else 20
        plates=int(sys.argv[5]) if len(sys.argv)>5 else 1;loss=float(sys.argv[6]) if len(sys.argv)>6 else .2
        blackout=int(sys.argv[7]) if len(sys.argv)>7 else 0
        adaptive=len(sys.argv)>8 and sys.argv[8]=="adaptive"
        run(seed,steps,128,loss,plates,4,False,120000,lease_ticks=360,report_mode=mode,refresh=refresh,blackout=blackout,adaptive=adaptive)
