"""Conditional single-pair replay. Only public N, pair ID and budget enter.
Pair and width may be selected by a separately disclosed rank audit.
Same exact fold, emits durable per-width progress. No time cap."""
import argparse,sys,json,time,resource
from pathlib import Path
P=Path(__file__).resolve().parent
A=P.parent/'iam-factorization-v0_9_10-lift'
if not A.exists():A=P.parent/'v0.9.10-lift'
sys.path.insert(0,str(A))
import cached_lift as C
from rectangle import grect, column_poly,subrect,kmulpoly
p=argparse.ArgumentParser()
p.add_argument('N',type=int)
p.add_argument('--pair',type=int,required=True)
p.add_argument('--lift-width',type=int,required=True)
p.add_argument('--max-width',type=int,required=True)
args=p.parse_args()
selected=next(x for x in C.pairs() if x['id']==args.pair)
C.pairs=lambda: (selected,)
start=time.monotonic()
def monitored(RA,ga,RB,gb,max_width,stats):
    old=0;P=None
    while old<max_width:
        w=min(max_width,max(1,2*old))
        print('START',w,'seconds',round(time.monotonic()-start,3),file=sys.stderr,flush=True)
        Q=column_poly(RB,gb,old+1,w-old)
        if old:
            r=subrect(RA,ga,RB,gb,P,old+1,w-old,1,old,stats)
            if r:return r
        r=subrect(RA,ga,RB,gb,Q,1,w,old+1,w-old,stats)
        if r:return r
        P=Q if old==0 else kmulpoly(RB,P,Q)
        stats['complete_width']=w;stats['covered']=w*w;old=w
        print('COMPLETE',w,'seconds',round(time.monotonic()-start,3),'rss_KiB',resource.getrusage(resource.RUSAGE_SELF).ru_maxrss,'nonunit_rows',stats['nonunit_rows'],file=sys.stderr,flush=True)
    return None
C.grect=monitored
r=C.solve(args.N,lift_width=args.lift_width,max_width=args.max_width,progress=True)
print(json.dumps(r,separators=(',',':')),flush=True)
