"""Generate human-readable benchmark evidence after all runs and witness audit."""
from pathlib import Path
import json
from math import isqrt,ceil
def load(name):return json.loads(Path(name+'.json').read_text())
samples=load('blind_inputs')['samples'];extension=load('extension_input')
audit=load('post_run_audit')
rows=[]
for c in samples+[extension]:
    raw=load(c['id']);r=raw.get('result',{})
    N=c['N'];h=isqrt(N)+1
    outcome=r.get('status',raw.get('status'))
    factor=str(r['factor'])+' × '+str(r['cofactor']) if 'factor' in r else '—'
    rows.append(f"| {c['id']} | {N.bit_length()} | {N} | {c['max_gaps']:,} | {outcome} | {factor} | {r.get('seconds',raw['wall_s']):.3f} | {raw['peak_kib']/2**20:.3f} | {r.get('tiles','—')} |")
z=load('known79_narrow');r=z['result']
ext=load('rough_50x50_extended');e=ext.get('result',{})
control_gap=r['witness_gap']
final99=audit[-1]
H=final99['full_bound'];L=final99['first_rank']
s=extension['max_width'];t=extension['tile_rows']
x=f"""# IAM v0.9.2 — width and resource frontier results

## Provenance and protocol

The predecessor v0.9.1 is frozen at f5a0e804350269dddc79f89e569251941ed441e4.
Source and original public sample budgets were committed at
fb7f67cfb9bcb8c2ea28b89507b0c1a91439e575 before benchmark execution.
The first launcher failed immediately (missing GNU time), before any
solver ran; b969008bec7b456fa228be4e1bf303db92ebe9b2 records the harness-only
amendment. No solver or sample changes. The expanded 99-bit budget and
first four raw results were committed at a34f89e6c5ace08129113ce6fd11596eb086d4a1
before the extension ran, and before the witness reveal.

Random distinct balanced prime pairs are selected conditional only on
non-smooth p-1,p+1,q-1,q+1,q-p (threshold in public manifest).
No rank-based rejection. The solver receives N and public caps only.
The witness digest in blind_inputs.json matches the subsequently
revealed witness file. All runs sequential; Python/libgmp, 7 GiB
virtual-address-space limit, exact packed arithmetic only.
Peak RSS from wait4 and solver wall times are single-run measurements.
See environment.txt, raw JSON, and audit logs.

## Fresh trials and budget extension

| Case | N bits | Public N | Gap budget | Outcome | Factorization | Solver s | Peak GiB | Tiles |
|---|---:|---|---:|---|---|---:|---:|---:|
"""+'\n'.join(rows)+f"""

For every successful result, the audit checks the exact recovered
product, primality of both generated factors, first rank, and gcd
(F_L,N). For every completed UNKNOWN_GAP_BUDGET, it independently
checks that the first rank exceeds the covered prefix. The extension
is a budget escalation on one existing input, not a fifth distinct
fresh input. Actual number of tiles visited depends on closure location.
A planned full public bound does not mean the entire bound was evaluated
after a factor was found.

## Post-run rank diagnostics (not engine inputs)

| Case | rho(p) | rho(q) | First rank | Public full bound |
|---|---:|---:|---:|---:|
"""+'\n'.join(f"| {a['id']} | {a['rank_p']:,} | {a['rank_q']:,} | {a['first_rank']:,} | {a['full_bound']:,} |" for a in audit)+f"""

## Known-input memory control

Same 79-bit N=328331064839061196352267, same full public bound
573001801777, same first gap {control_gap:,} and exact factors.
Not a new blind recovery.

| Version | Width | Tiles | Time s | Peak KiB |
|---|---:|---:|---:|---:|
| v0.9.1 | 756969 | 1 | 17.612731 | 1117284 |
| v0.9.2 | {r['width']} | {r['tiles']} | {r['seconds']:.6f} | {z['peak_kib']} |

Peak reduction {(1-z['peak_kib']/1117284)*100:.2f}%; v0.9.2 reached
{r['examined_prefix']:,}, greater than four width-squared blocks.
This is an end-to-end single-run comparison of the two kernels,
not controlled repeated statistical timing. The v0.9.1 value comes
from its published native79_full_streamed.json; v0.9.2 uses wait4.
The new algorithm deliberately reduces width and reuses the
packed coefficient string across windows.

## Actual limit

For the 99-bit input the full public bound is {H:,}; the actual
first rank is {L:,} (known only after completion).
Expansion uses width {s:,}, tile rows {t:,}, and planned
coverage {extension['max_gaps']:,}. The extension examined
{e.get('examined_prefix',0):,} gaps ({100*e.get('examined_prefix',0)/H:.3f}% of full bound).
A balanced full-bound s=27,188,244 would require roughly 12.76 GiB
for packed A+B+C alone (84-byte slots), exceeding the address-space
guard even before GMP allocations. The extension's tiled geometry
would require {ceil(H/(s*t))} tiles to exhaust H. We did not attempt
a full 99-bit search or OOM test. No mathematical breakdown or
universal bit-size ceiling follows from these measurements.

The next scaling constraint is now the count and cost of exact
convolution windows. Reducing coefficient width or splitting the
coefficient axis and accumulating partial exact convolutions can
bound memory further, but increases repeated work. Full coverage
still has exponential bit complexity. No P=NP, polynomial-time
factoring, or conventional factorization-record claim.
"""
Path('RESULTS.md').write_text(x)
