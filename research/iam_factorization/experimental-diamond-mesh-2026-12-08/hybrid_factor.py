"""Experimental adapter: retain the exact sewn prime interface, then add
the independent lifted-diamond relation collector as an optional route.
Never maps a passed screen or a timed-out factor search to PRIME."""
import argparse,json,math,sys
from pathlib import Path
from parallel_cases import run as run_mesh
from improve import choose
P=Path(__file__).resolve().parent

def config(n,workers):
    b=n.bit_length()
    if b<=100:B,M,LP,cap=3000,8192,32,1500
    elif b<=128:B,M,LP,cap=10000,16384,48,2000
    elif b<=160:B,M,LP,cap=22000,16384,24,20000
    elif b<=192:B,M,LP,cap=100000,32768,24,30000
    elif b<=224:B,M,LP,cap=300000,32768,24,100000
    else:B,M,LP,cap=800000,65536,24,600000
    return (choose(n),B,M,LP,cap,1,1,workers)

def solve(n,*,mode='factor',sewn_path=None,native_width=64,workers=1,wall_cap=180):
    if n<2 or workers<1 or wall_cap<=0 or (native_width!=0 and not 3<=native_width<100000):raise ValueError('invalid request')
    path=Path(sewn_path) if sewn_path else P.parent/'v0.9.12-sewn'
    sys.path.insert(0,str(path))
    from prime_kernel import run
    r=run(n,mode='prove' if mode=='factor' else mode)
    if mode!='factor' or r['status'] in ('PRIME','FACTOR'):return r
    native=None
    if native_width:
        from sewn_solver import solve as sewn
        native=sewn(n,lift_width=256,max_width=native_width)
        if native['status']=='FACTOR':return native
    cr=config(n,workers)
    z=run_mesh({'id':'hybrid','N':n,'bits':n.bit_length(),'kind':'user'},'v5',cr,wall_cap)
    if z['status']=='FACTOR':assert z['factor']*z['cofactor']==n
    return dict(N=n,status=z['status'] if z['status']=='FACTOR' else r['status'],prior=r,
                native_status=native.get('status') if native else 'SKIPPED',relation_status=z['status'],relation=z)
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('N',type=int);p.add_argument('--mode',choices=('screen','prove','factor'),default='factor')
    p.add_argument('--sewn-path');p.add_argument('--native-width',type=int,default=64);p.add_argument('--workers',type=int,default=1);p.add_argument('--wall-cap',type=int,default=180)
    kw=vars(p.parse_args());N=kw.pop('N');print(json.dumps(solve(N,**kw),separators=(',',':')))
