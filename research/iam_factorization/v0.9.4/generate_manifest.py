"""Generate blind inputs and separate witness manifest. Requires SymPy only here."""
import hashlib,json,random,secrets,sys
from pathlib import Path
import sympy as sp

# Factor width, minimum largest prime divisor threshold, solver width cap.
PLAN=((56,2**20,2**21),(64,2**24,2**21))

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
                           max_width=width,max_gaps=2**42,cycles_cap=6,base_atlas=200,
                           tile_rows=min(width,2**21),timeout_s=180,
                           max_family_checks=100000,backend="gmp"))
    truth=dict(seed=seed,witnesses=witnesses)
    inputs=dict(schema="iam-v0.9.4-blind-v1",commitment=hashlib.sha256(canonical(truth)).hexdigest(),
                samples=public,
                known_controls=[dict(id="known111_recursive",N=2237843315884842978004331564962987,
                             max_width=2**21,max_gaps=2**42,tile_rows=2**21,timeout_s=180,
                             cycles_cap=6,base_atlas=200,backend="gmp",max_family_checks=100000)])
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
        print(c["id"],"N bits",c["N"].bit_length(),"public N",c["N"],"width",c["max_width"])
