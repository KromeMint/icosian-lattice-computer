#!/usr/bin/env python3
"""IAM Boolean v0.5 command line."""
import argparse,json,sys
from pathlib import Path
from solver import solve, parse_dimacs, Limits
from carrier import truth_vertex,walsh_vertex,coefficients,mask_bits,gate_word,ALPHA,power

def main():
    p=argparse.ArgumentParser(description=__doc__)
    sub=p.add_subparsers(dest="cmd",required=True)
    sub.add_parser("verify")
    b=sub.add_parser("bench");b.add_argument("--output",default="results");b.add_argument("--kernel",choices=("hybrid","sparse"),default="hybrid")
    g=sub.add_parser("gate");g.add_argument("truth",help="four bits in order 00,01,10,11")
    s=sub.add_parser("solve");s.add_argument("cnf");s.add_argument("--order",choices=("min-frontier","natural"),default="min-frontier")
    s.add_argument("--kernel",choices=("dag","stream","orbit","nonlinear","differential","hybrid","sparse"),default="dag")
    s.add_argument("--dag-join",choices=("pairwise","fused"),default="pairwise")
    s.add_argument("--dag-max-nodes",type=int,default=300000)
    s.add_argument("--dag-max-work",type=int,default=3000000)
    s.add_argument("--dag-max-cache",type=int,default=500000)
    s.add_argument("--dag-gc-threshold",type=int,default=75000)
    s.add_argument("--dag-cache-policy",choices=("stop","evict"),default="stop")
    s.add_argument("--max-products",type=int,default=5_000_000)
    s.add_argument("--max-butterflies",type=int,default=15_000_000)
    s.add_argument("--max-terms",type=int,default=131072)
    s.add_argument("--max-frontier",type=int,default=24)
    s.add_argument("--max-bits",type=int,default=4096)
    s.add_argument("--orbit-mode",choices=("raw","linear","signed"),default="signed")
    s.add_argument("--orbit-max-work",type=int,default=30000000)
    s.add_argument("--orbit-max-cache",type=int,default=500000)
    s.add_argument("--orbit-width",type=int,default=24)
    s.add_argument("--orbit-rounds",type=int,default=2)
    s.add_argument("--orbit-exact-small",type=int,default=0)
    s.add_argument("--orbit-core-width",type=int,default=None)
    s.add_argument("--nonlinear-order",choices=("reverse","natural"),default="reverse")
    s.add_argument("--differential-mode",choices=("signed","fused","goals"),default="goals")
    s.add_argument("--count-only",action="store_true")
    a=p.parse_args()
    if a.cmd=="verify":
        from verify import verify
        verify()
        from verify_dag import verify as verify_dag
        verify_dag()
        from verify_stream import verify as verify_stream
        verify_stream()
        from verify_orbit import verify as verify_orbit
        verify_orbit()
        from verify_nonlinear import verify as verify_nonlinear
        verify_nonlinear()
        from verify_differential import verify as verify_differential
        verify_differential()
    elif a.cmd=="bench":
        from bench import run
        run(a.output,a.kernel)
    elif a.cmd=="gate":
        if len(a.truth)!=4 or set(a.truth)-set("01"):p.error("truth must contain exactly four bits")
        bits=tuple(map(int,a.truth))
        print(json.dumps(dict(truth=bits,doubled_truth_quaternion=truth_vertex(bits),doubled_spectral_quaternion=walsh_vertex(truth_vertex(bits)),integer_word_exponents=coefficients(bits),clock_ticks=[15*v for v in bits],verified=all(gate_word(bits,x,y)==power(ALPHA,bits[2*x+y]) for x in (0,1) for y in (0,1))),indent=2))
    elif a.cmd=="solve":
        n,cs=parse_dimacs(Path(a.cnf).read_text())
        if a.kernel=="differential":
            from differential import solve_differential,Limits as DifferentialLimits
            out=solve_differential(n,cs,limits=DifferentialLimits(a.dag_max_work,a.dag_max_nodes,a.dag_max_cache,a.max_bits),witness=not a.count_only,order=a.nonlinear_order,fused=a.differential_mode!="signed",goals=a.differential_mode=="goals")
        elif a.kernel=="nonlinear":
            from nonlinear import solve_nonlinear,Limits as NonlinearLimits
            out=solve_nonlinear(n,cs,limits=NonlinearLimits(a.dag_max_work,a.dag_max_nodes,a.dag_max_cache,a.max_bits),witness=not a.count_only,order=a.nonlinear_order)
        elif a.kernel=="orbit":
            from orbit_stream import solve_orbit,OrbitLimits
            lim=OrbitLimits(max_work=a.orbit_max_work,max_cache=a.orbit_max_cache,max_bits=a.max_bits,orbit_width=a.orbit_width,refine_rounds=a.orbit_rounds,exact_small=a.orbit_exact_small)
            out=solve_orbit(n,cs,limits=lim,orbit=a.orbit_mode=="signed",linear=a.orbit_mode!="raw",witness=not a.count_only,core_width=a.orbit_core_width)
        elif a.kernel=="stream":
            from fold_stream import solve_stream,DAGLimits
            out=solve_stream(n,cs,limits=DAGLimits(max_nodes=a.dag_max_nodes,max_work=a.dag_max_work,max_bits=a.max_bits,max_cache=a.dag_max_cache,gc_threshold=0),witness=not a.count_only)
        elif a.kernel=="dag":
            from fold_dag import solve_dag,DAGLimits
            out=solve_dag(n,cs,order=a.order,limits=DAGLimits(max_nodes=a.dag_max_nodes,max_work=a.dag_max_work,max_bits=a.max_bits,max_cache=a.dag_max_cache,gc_threshold=a.dag_gc_threshold),witness=not a.count_only,join=a.dag_join,cache_policy=a.dag_cache_policy)
        else:
            out=solve(n,cs,order=a.order,kernel=a.kernel,limits=Limits(a.max_products,a.max_terms,a.max_frontier,a.max_bits,a.max_butterflies),witness=not a.count_only)
        print(json.dumps(out.as_dict(),indent=2))
        return 2 if out.status=="UNKNOWN_BUDGET" else 0
    return 0
if __name__=="__main__":
    try:sys.exit(main())
    except (ValueError,OSError) as exc:
        print(f"error: {exc}",file=sys.stderr);sys.exit(2)
