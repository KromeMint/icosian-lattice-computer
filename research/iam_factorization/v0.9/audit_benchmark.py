"""Independent witness, selection, budget and factor verification."""
import hashlib,json,math
from pathlib import Path
from generate_manifest import canonical,generate
from golden import fib_pair
def prime_trial(n):
    if n<2:return False
    if n%2==0:return n==2
    return all(n%d for d in range(3,math.isqrt(n)+1,2))
m=json.loads(Path("blind_inputs.json").read_text())
w=json.loads(Path("witnesses.json").read_text())
r=json.loads(Path("benchmark_results.json").read_text())
assert hashlib.sha256(canonical(w)).hexdigest()==m["commitment"]
m2,w2=generate(w["seed"]);assert m2==m and w2==w
assert len(r)==len(m["samples"])+len(m["known_controls"])
byid={x["id"]:x for x in r};assert len(byid)==len(r)
for s,t in zip(m["samples"],w["witnesses"]):
    assert s["id"]==t["id"]
    p,q=t["p"],t["q"];n=s["N"]
    assert p<q and p*q==n and p.bit_length()==q.bit_length()==s["factor_bits"]
    assert prime_trial(p) and prime_trial(q)
    assert t["quantities"]==[p-1,p+1,q-1,q+1,q-p]
    for x,fac in zip(t["quantities"],t["factorizations"]):
        assert math.prod(k**v for k,v in fac)==x
        assert len({k for k,v in fac})==len(fac)
        assert all(prime_trial(k) and v>0 for k,v in fac)
        assert max(k for k,v in fac)>s["threshold"]
    z=byid[s["id"]]
    assert z["status"] in ("FACTOR","UNKNOWN_GAP_BUDGET","UNKNOWN_FAMILY_BUDGET")
    if z["status"]=="FACTOR":
        assert sorted([z["factor"],z["cofactor"]])==[p,q]
        if z["witness_gap"] is not None:
            assert math.gcd(fib_pair(z["witness_gap"],n)[0],n)==z["factor"]
    print("PASS",s["id"],z["status"],"draws",t["draws"],"largest divisors",
          [max(k for k,v in f) for f in t["factorizations"]])
for s in m["samples"]+m["known_controls"]:
    z=byid[s["id"]];n=s["N"]
    assert z["N"]==n and z["backend"]==s["backend"]
    assert z["full_gap_bound"]==math.isqrt(n)+1
    assert z["gap_budget"]==min(z["full_gap_bound"],s["max_width"]**2)
    assert z["width"]==math.isqrt(z["gap_budget"]-1)+1<=s["max_width"]
    assert z["examined_prefix"]<=z["gap_budget"]
    assert z["baby_evaluations"]<=z["width"]
    assert z["giant_evaluations"]<=z["planned_rows"]
    assert z["family_checks"]<=s["max_family_checks"]
    if z["status"]=="UNKNOWN_GAP_BUDGET":
        assert z["examined_prefix"]==z["gap_budget"]<z["full_gap_bound"]
    if z["status"]=="FACTOR":
        assert 1<z["factor"]<n and z["factor"]*z["cofactor"]==n
print("PASS commitment, exact seed replay, trial primality, nonsmoothness, all budgets and recovered products")
