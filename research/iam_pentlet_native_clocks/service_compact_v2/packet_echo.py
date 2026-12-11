#!/usr/bin/env python3
"""Packet-relative confirmation, separate endpoint model, native signed seats."""
from compact_service import PHASE, C, SEEDS, period, step
from random import Random
from collections import Counter
from heapq import heappush, heappop

W=8; MASK=(1<<W)-1; P=period(W); CI={y:x for x,y in enumerate(C)}
def advance(t):return C[t[0]],step(t[1],W)
def retreat(t):
    x,(a,b)=t;return CI[x],((b-a)&MASK,a)
def lag(a,b):
    """Forward distance in one signed-seat orbit, checked against full tag."""
    s,i=PHASE[a[0]];r,j=PHASE[b[0]]
    if s!=r:return None
    d=(j-i)%30;t=b
    for _ in range(d):t=retreat(t)
    return d if t==a else None

def encode(front,packet):
    d=lag(front,packet)
    if d is None:raise ValueError('front outside packet window')
    return d

def decode(packet,word):
    if not 0<=word<30:return None
    for _ in range(word):packet=retreat(packet)
    return packet

def controls():
    n=bad=0
    for seed in SEEDS:
        tags=[(seed,(1,0))]
        for _ in range(P-1):tags.append(advance(tags[-1]))
        assert advance(tags[-1])==tags[0] and len(set(tags))==P
        for i,t in enumerate(tags):
            for d in range(30):
                f=tags[(i-d)%P];assert encode(f,t)==d and decode(t,d)==f;n+=1
            for f in (tags[(i-30)%P],tags[(i+1)%P],tags[(i-60)%P]):
                assert lag(f,t) is None;bad+=1
            for word in (30,31):assert decode(t,word) is None;bad+=1
    print('CODEC',n,'valid',bad,'invalid controls',flush=True)

# Endpoint state: sender knows only issued tags and delivered reports;
# receiver knows its own head, buffered values and delivered confirmation.
# The event harness supplies loss, delay, duplication and oracle checking.
def run(seed,lane,loss,steps=4000):
    rng=Random(seed);start=(SEEDS[lane],(1,0));front=nxt=head=known=start
    sent={};buf={};events=[];serial=0;st=Counter();peak=0
    issued=consumed=retired=0 # harness counters, not used for endpoint ordering
    expected=Random(seed+999);values=[expected.getrandbits(28) for _ in range(steps)]
    def send(now,kind,msg):
        nonlocal serial,peak
        st[kind+'_launch']+=1
        if rng.random()<loss:st[kind+'_loss']+=1;return
        for _ in range(1+int(rng.random()<.25)):
            serial+=1;heappush(events,(now+rng.randint(1,16),serial,kind,msg))
        peak=max(peak,len(events))
    for now in range(1,steps*100+1):
        while events and events[0][0]==now:
            _,_,kind,msg=heappop(events)
            if kind=='data':
                tag,word,value=msg;d=lag(head,tag)
                if d is None:st['stale_data']+=1;continue
                candidate=decode(tag,word);assert candidate is not None
                age=lag(candidate,head);assert age is not None
                # Known may be exactly 30 behind head, so compare the two
                # candidates using the full native clock, not a 30-seat alias.
                back=head;oldage=None
                for k in range(31):
                    if back==known:oldage=k;break
                    back=retreat(back)
                assert oldage is not None
                if age<oldage:known=candidate;st['echo_advance']+=1
                if tag in buf:assert buf[tag]==value;st['duplicate_data']+=1
                else:buf[tag]=value
            else:
                target=msg;tmp=front;prefix=[]
                while tmp!=target and len(prefix)<30 and tmp in sent:
                    prefix.append(tmp);tmp=advance(tmp)
                if tmp!=target:st['stale_report']+=1;continue
                if not prefix:st['empty_report']+=1
                for t in prefix:del sent[t]
                front=target;retired+=len(prefix);st['max_batch']=max(st['max_batch'],len(prefix))
                assert retired<=consumed # oracle only
        if head in buf:
            assert buf.pop(head)==values[consumed];head=advance(head);consumed+=1
        if issued<steps and len(sent)<30:
            assert nxt not in sent;sent[nxt]=values[issued];nxt=advance(nxt);issued+=1
        if sent:
            # Random retry selection uses only the sender's issued dictionary.
            tag=rng.choice(tuple(sent));send(now,'data',(tag,encode(front,tag),sent[tag]))
        if now%7==0 and head!=known:send(now,'report',head)
        assert len(sent)==issued-retired<=30 and 0<=retired<=consumed<=issued
        assert len(buf)<=30 and len(events)<=64
        # Lifetime oracle: generation advance bounded by one issue/consume per tick.
        # A packet delayed <=16 ticks cannot survive a full 1920-tag wrap.
        if consumed==retired==issued==steps:
            assert not sent and not buf;break
    else:raise AssertionError('timeout')
    print('RUN',seed,lane,loss,'commits',consumed,'credits',retired,'ticks',now,'peak_events',peak,dict(sorted(st.items())),flush=True)
    return st

if __name__=='__main__':
    controls()
    for lane in range(4):run(2900+lane,lane,.35)
