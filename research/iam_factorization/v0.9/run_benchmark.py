"""Blind run: reads only public integers and protocol limits. No truth oracle."""
import json
from pathlib import Path
from engine import solve

manifest=json.loads(Path("blind_inputs.json").read_text())
out=Path("benchmark_results.json")
if out.exists():raise SystemExit("refusing to overwrite prior benchmark evidence")
results=[]
for sample in manifest["samples"]+manifest["known_controls"]:
    tag=sample["id"]
    print("START",tag,"N",sample["N"],"bits",sample["N"].bit_length(),
          "width",sample["max_width"],flush=True)
    r=solve(sample["N"],max_width=sample["max_width"],
            max_family_checks=sample["max_family_checks"],backend=sample["backend"])
    r["id"]=tag
    results.append(r)
    tmp=out.with_suffix(".tmp")
    tmp.write_text(json.dumps(results,indent=2)+"\n");tmp.replace(out)
    print("RESULT",tag,r["status"],r["method"],"factor",r.get("factor"),
          "prefix",r["examined_prefix"],"seconds",r["seconds"],flush=True)
