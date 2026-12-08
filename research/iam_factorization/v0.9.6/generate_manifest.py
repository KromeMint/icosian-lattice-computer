"""Generate blind inputs and separate witness manifest. Requires SymPy only here."""
import hashlib,json,random,secrets,sys
from pathlib import Path
import sympy as sp

# Factor width, minimum largest prime divisor threshold, solver width cap.
PLAN=((64,2**24,2**19),)

def canonical(obj):
    return json.dumps(obj,sort_keys=True,separators=(",",":")).encode()

def sample_prime(bits,rng):
    while True:
        p=rng.getrandbits(bits)|(1<<(bits-1))|1
        if sp.isprime(p):return p

def generate(seed):
    rng=random.Random(int(seed,16));witnesses=[];public=[]
    for bits,T,width in PLAN:
        draws=0
        while True:
            p,q=sorted((sample_prime(bits,rng),sample_prime(bits,rng)))
            draws+=1
            if p==q:continue
            qs=[p-1,p+1,q-1,q+1,q-p]
            fs=[[[int(k),int(v)] for k,v in sorted(sp.factorint(x).items())] for x in qs]
            if min(max(k for k,v in f) for f in fs)>T:break
        tag=f"rough_{bits}x{bits}"
        w=dict(id=tag,p=p,q=q,quantities=qs,factorizations=fs,draws=draws)
        witnesses.append(w)
        public.append(dict(id=tag,N=p*q,factor_bits=bits,threshold=T,
                           fold_width=width,lift_width=2**21,max_gaps=2**38,max_arms=0,timeout_s=180,backend="gmp"))
    truth=dict(seed=seed,witnesses=witnesses)
    inputs=dict(schema="iam-v0.9.6-blind-v1",commitment=hashlib.sha256(canonical(truth)).hexdigest(),
                samples=public,
                known_controls=[dict(id="known127_planes",N=108983444989636181744059615669136345819,
                             lift_width=2**21,fold_width=2**19,max_gaps=2**38,max_arms=0,
                             timeout_s=180,backend="gmp")])
    return inputs,truth

if __name__=="__main__":
    if len(sys.argv)!=2:raise SystemExit("usage: generate_manifest.py PATH_TO_SEALED_WITNESSES")
    target=Path(sys.argv[1])
    if target.exists() or Path("blind_inputs.json").exists():raise SystemExit("refusing to overwrite")
    seed=secrets.token_hex(16)
    inputs,truth=generate(seed)
    target.parent.mkdir(parents=True,exist_ok=True)
    target.write_text(json.dumps(truth,indent=2)+"\n")
    Path("blind_inputs.json").write_text(json.dumps(inputs,indent=2)+"\n")
    print("Committed witness digest:",inputs["commitment"])
    for c in inputs["samples"]:
        print(c["id"],"N bits",c["N"].bit_length(),"public N",c["N"],"width",c["fold_width"])
