# Cross-line research qualification — 2026-12-11

Scope: fresh regression of the archived native orthogonal-clock, arithmetic, storage, routing, relocation, live reservation and compact endpoint lines, plus independent exact geometry/capacity/string-identity checks. This is not a complete build/test of every accessible repository or a silicon rerun. Input E2 archive SHA256 c0183791f63fb1d231717f104db9f460eb3566cf7eaa98d33ae490a1a5957105; original V2 archive SHA256 da02511539b0d7eb8f27022fd05b90e3eaf1e0ed63705dbdf1d69d246311b291. Python 3.13.5, five reported CPUs. No verilator, iverilog, yosys or KV260 hardware available. Host wall times include imports and concurrent runs and are not performance comparisons.

## Fresh qualification

21 initial jobs: 20 PASS, one fixture failure (V2 historical clock_1080.csv absent from E2). Original V2 archive extracted separately; historical and census rerun completed. No source changes. Seven additional regression jobs passed, including two deliberate incomplete-machine controls. Independent cross-check script passed. In total 30 successful test invocations out of 30 intended checks after resolving the packaging failure; 31 attempts including the failed fixture invocation. A negative control PASS means the expected failure was reproduced, not that the machine completed.

| Test | Fresh observed result |
|---|---|
| Geometry V2 original | 1080 historical rows, 1080 distinct joint H180 records; full reference pair period census reproduced |
| Radial V5 | 3840 exhaustive states, 2100 lag checks, 2089 limit rejects, 2100 deliberate wrap aliases |
| V8 routing | at 4/8/16 requests all 100 batches fully routed; at 120 requests local 10766/12000 vs matching oracle 11995/12000, 4 oracle-deficient batches; 4800 credit deliveries across four capacities |
| V18 limbs | 91854 signed add/sub checks; 14 intentional overflow rejections; 40000 recurrence commits; 720 exact frame transport checks; widths tested through 4096 bits |
| V19 bounded sums | 12048 checked sums including 7838 correct overflow rejections |
| V20 finite pool | localized exhaustion with 89 free outside neighborhood; atomic denial and reclaim |
| V21 ownership | full-neighborhood replacement, unchanged failure, off-neighborhood exclusion |
| V22 placement | 18356 exact toy placement checks; registered triple support intersections 2 |
| V25 mobility | 14400 ordered-pair frame controls; 120/3600/10680 at 0/1/2 orthogonal hops, modeled seam per pair |
| V26 waves | shared relay 134 vs 67 ticks; 30636 parallel frame checks |
| V28 fairness | 65596 rotating-grant controls |
| V29 shared-frontier ablation | 2976 prefix/codec controls |
| E1 compact | 7680 projections, 929280 window checks, 53760 full decodes, 161280 rejects, 7680 deliberate aliases |
| E2 packet relative | 230400 valid codec checks, 38400 invalid; 26000 values and credits across five bounded-delay link simulations |
| Independent mixed geometry | 14400 pair products, 600 distinct, multiplicity 24, 24 intersection, 216 union, 216 integral-trace and 384 depth-one distinct products; 257 registered mixed-power/inverse checks through power 256 |
| Independent holonomy | registered 720 lifted/360 projected, 3 projected returns per anchor; extended 14400 lifted/7200 projected, 60 per anchor |
| Independent same-pool capacity | 80640 bit-isolation writes and 16047360 other-cell comparisons; both pools drained |
| Independent finite differences | 871 root/terminator checks across degrees 0..12; this is a standard identity check, not a proof audit of the whole String Mathematics corpus |

## Live-model workloads (fresh)

case,commits,credits,ticks,peak_cells,remaining,moves
V21 placement seed202,400,800,688,160,0,0
V22 placement seed202,400,800,708,153,0,0
V22 wide 2048-bit 50% loss seed204,160,320,471,1500,0,0
V23 negative fragmentation seed301,516,1032,2500,171,140,0
V24 delayed repair same seed301,600,1200,2745,190,0,14
V26 route-aware early repair seed301,600,1200,1311,190,0,2
V27 16-bit two plates seed2701,160,320,11513,43,0,0
V27 unprotected negative seed2704,60,120,50000,96,84,2076
V27 protected 4 slots seed2704,80,160,19548,99,0,76
V27 protected 1 slot seed2704,80,160,53277,117,0,343
V28 bounded 360 seed2704,80,160,20373,99,0,86
V29 shared-frontier 23-bit seed2704,80,160,18207,96,0,75
V29 shared-frontier 3000-tick blackout seed2701,160,320,11928,81,0,0

V22 forecast 1443->5113/5434 and actual reuse 1422->4417 vs V21 (same seed, different realized trace); ticks increased 688->708. V23 incomplete control and V24 repair reproduce; V27 unprotected churn and protected recovery reproduce. V27 4-slot three-way 541 ticks, 8 commits during relocation; 2.73x modeled elapsed improvement vs 1 slot, not measured FPGA throughput. V29 ablation uses shared sender frontier; not mainline receiver-refresh V29 or independent E2, so must not be used as endpoint-local bandwidth claim. E2 packet-relative confirmation is 5 bits (not full packet identity), 30-seat window and 1..16 tick delayed duplicates; no full-period stale-lifetime guarantee or integrated H6 model.

## Interpretation

Native arithmetic and geometric group structure: strong repeatable exact software evidence. Memory: 26880 payload bits per fully provisioned plate, 53760 for two tested plates, with owner/control/scratch excluded; no addition of redundant views, orientation or holonomy counts to independent capacity. 216-plate payload projection is conditional on physical backing and not the prior 7-bit node silicon. Local routing/placement is not universally optimal, and fair repair opportunities do not imply universal progress. V27+ host scans, descriptors, transient staging and callbacks remain, so nativity at arithmetic/path level does not imply a decentralized physical implementation. Several older benchmarks intentionally use abstract delivery/ACK schedules. Different model ticks cannot be divided across dissimilar protocols as a hardware speed comparison. Separate research paths preserved.

Historical silicon, geometry memory, physics and math evidence assessed separately in README.md. Next qualification: endpoint-local E2 into live fabric with explicit bounded metadata, physical staging and actual RTL, while keeping geometric-memory and physics paths separate. Reproduce with bench.py, independent.py, extra.py and the pinned archives. Raw logs included in local audit package; this committed file records the numerical results rather than all raw output.
