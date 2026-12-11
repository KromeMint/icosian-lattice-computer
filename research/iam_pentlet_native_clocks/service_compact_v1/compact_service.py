#!/usr/bin/env python3
"""Independent compact causal header experiment; historical registration."""
from mixed_v27 import PORT, C, SEEDS, tick, period
from native_lag_v5 import step
from collections import Counter

# Registered signed seat phase, plus the existing low-five-bit golden pair.
# Static rank tables, not additional mutable clocks or payload state.
PHASE={}
for s,seed in enumerate(SEEDS):
    x=seed
    for j in range(30):
        assert x not in PHASE;PHASE[x]=(s,j);x=C[x]
    assert x==seed
RAD={};q=(1,0)
for j in range(48):
    assert q not in RAD;RAD[q]=j;q=step(q,5)
assert q==(1,0) and period(5)==240

def encode(tag):
    x,(a,b)=tag;s,j=PHASE[x];r=RAD[a&31,b&31]
    assert (r-j)%6==0
    # Solve n=j+30*k modulo 48. 5 inverse modulo 8 is 5.
    return j+30*((5*((r-j)//6))%8)

def displacement(local,word,back=60,forward=60):
    assert 0<=back and 0<=forward and back+forward<240
    if not 0<=word<240:return None
    d=(word-encode(local))%240
    if d<=forward:return d
    if d>=240-back:return d-240
    return None

def decode(local,word,back=60,forward=60,w=8):
    d=displacement(local,word,back,forward)
    return None if d is None else tick(local,C,d%period(w),w)

def controls():
    # Entire full-width tag cycle, plus exact reconstruction of each nearby tag.
    P=period(8);projections=0;checks=0;rejects=0;aliases=0;actual=0
    for s,seed in enumerate(SEEDS):
        tags=[];t=(seed,(1,0))
        for n in range(P):
            tags.append(t);assert encode(t)==n%240;t=(C[t[0]],step(t[1],8));projections+=1
        assert t==tags[0] and len(set(tags))==P
        for n,local in enumerate(tags):
            for d in range(-60,61):
                target=tags[(n+d)%P];word=encode(target)
                assert displacement(local,word)==d
                # Independent iterative oracle gives exact full tag.
                assert tags[(n+displacement(local,word))%P]==target;checks+=1
            # Full decoder at boundary offsets, including joint-clock wrap.
            for d in (-60,-30,-1,0,1,30,60):
                target=tags[(n+d)%P];assert decode(local,encode(target))==target;actual+=1
            for d in (61,90,120,150,179):
                assert decode(local,(n+d)%240) is None;rejects+=1
            for word in range(240,256):
                assert decode(local,word) is None;rejects+=1
        for n in range(P):
            assert encode(tags[n])==encode(tags[(n+240)%P]) and tags[n]!=tags[(n+240)%P];aliases+=1
    print('PROJECTIONS',projections,'WINDOW_CHECKS',checks,'FULL_DECODES',actual,'REJECTIONS',rejects,'DELIBERATE_ALIASES',aliases,flush=True)
    # The prior 7-bit (period 120) projection aliases +/-60 exactly.
    assert (60%120)==(-60%120)
    print('BOUND 8-bit modulus 240, unique [-60,60]; 7-bit modulus 120 aliases endpoints',flush=True)
    # H6 phase reservation cost as in V29/V30; ingress is registered.
    histogram=Counter();total1=total3=0
    for key,(p,q,nodes) in PORT.items():
        h=len(nodes)-1
        a1=p+1+h;a3=p+3+h
        t1=a1+(q-a1)%30-p;t3=a3+(q-a3)%30-p
        assert t1<=t3
        histogram[t3-t1]+=1;total1+=t1;total3+=t3
        print('PORT',key,'hops',h,'one_word_ticks',t1,'three_word_ticks',t3,flush=True)
    print('H6_TOTAL',total1,total3,'saved_ticks_histogram',sorted(histogram.items()),flush=True)
if __name__=='__main__':controls()
