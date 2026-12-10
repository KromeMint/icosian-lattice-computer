#!/usr/bin/env python3
"""V30: carry confirmed causal frontier on successful ordinary data delivery."""
import cumulative_v29 as v

def advance_echo(old, new, C, tick, w):
    # Tested bounded lifetime: valid forward/stale displacements <=60.
    if old == new:return old
    a,b=old,new
    for _ in range(60):
        a=tick(a,C,1,w);b=tick(b,C,1,w)
        if a==new:return new
        if b==old:return old
    raise AssertionError('echo outside tested displacement bound')

src=v.src

def patch(old,new):
    global src
    assert src.count(old)==1,old
    src=src.replace(old,new)

patch('adaptive=False):','adaptive=False,echo=True):')
patch('    last_report={k:None', '    known=dict(confirmed) # initially agreed seed; thereafter only updated on delivered headers\n    last_report={k:None')
patch('            gap=min(refresh,','            if echo and known[link]==head:st[\'suppressed_portals\']+=1;continue\n            gap=min(refresh,')
patch('digits=p.read(b[0],o[0]);duration=len(digits)*((len(path)-1)*33+1)', '''digits=p.read(b[0],o[0]);duration=len(digits)*((len(path)-1)*33+1)
                header,_,header_words=encode_report(confirmed[s,d]) if echo else (None,None,0)
                duration+=header_words*(len(path)-1)''')
patch('path=path,digits=digits,duration=duration):','path=path,digits=digits,duration=duration,header=header):')
patch("                    raw=unpack(m,digits);p.write",'''                    if header is not None:
                        link=(s,d);old=known[link]
                        known[link]=advance_echo(old,header,C,tick,w)
                        st['echo_received']+=1;st['echo_advanced']+=known[link]!=old
                    raw=unpack(m,digits);p.write''')
patch("if f.launch('data',set(path)|base,now,duration,finish):pending.add(key)","if f.launch('data',set(path)|base,now,duration,finish):\n                    pending.add(key);st['header_words']+=header_words*(len(path)-1)")
patch('adaptive=adaptive,ticks=now','adaptive=adaptive,echo=echo,ticks=now')
ns=dict(v.ns,advance_echo=advance_echo);exec(src,ns);run=ns['run']


def controls():
    C=v.v.v.C;tick=v.v.v.tick;period=v.v.v.period;seeds=v.v.v.SEEDS;w=8;n=0
    for s in range(4):
        for start in (0,period(w)-31,period(w)-1):
            old=tick((seeds[s],(1,0)),C,start,w)
            for k in range(61):
                new=tick(old,C,k,w)
                assert advance_echo(old,new,C,tick,w)==new
                assert advance_echo(new,old,C,tick,w)==new;n+=2
    print('ECHO controls',n,flush=True)

if __name__=='__main__':
    import sys
    if sys.argv[1:]==['controls']:controls()
    else:
        seed=int(sys.argv[1]);refresh=int(sys.argv[2]);steps=int(sys.argv[3]) if len(sys.argv)>3 else 20
        run(seed,steps,128,.2,1,4,False,60000,lease_ticks=360,refresh=refresh,echo=True)
