# Co-Resident Self-Certifying Substrate — Silicon Verification

**Date:** 2026-09-10  **Part:** AMD Kria KV260 / xck26-sfvc784-2LV-c (Zynq UltraScale+)
**Design:** the two faithful forms of the group tick C = g₅·q·g₆ on one die —
`golden_machine_simd` (N=8, arithmetic proof) + `prime_group_tick` (permutation), a shared
FSM, and a single ILA capturing both per node.

## Result

Both forms ran from one silicon capture and were cross-certified against each other:

```
CORES_RESULT  samples=1024
  ARITH  unknown=0  distinct=120/120                 -> PASS   (C^15 = -I)
  PERM   bad=0  distinct=120/120  setEQ=True          -> PASS   (sigma^15 = antipode)
  CROSS  value-index == perm-label  1024/1024         -> PASS   (same group element)
  VERDICT = PASS
```

- **ARITH** — the exact ℤ[φ] arithmetic engine gives C¹⁵ = −I over all 120 nodes.
- **PERM** — the permutation engine gives σ¹⁵ = the antipodal permutation: all 120 labels
  present, distinct, forming the complete node set.
- **CROSS** — for every captured sample, the arithmetic value's node index equals the
  permutation's label. The two forms are **the same group element**, proven live on the chip.

The cross-check is phase-independent by construction: one read index drives both probes each
cycle, so per sample the arithmetic value's index must equal the permutation label — no
capture-alignment is assumed.

## What it proves

The group tick has two faithful forms — an **arithmetic** form that carries exact quaternion
values and *proves* correctness (DSP-heavy), and a **permutation** form that carries only node
labels and *is native to the fabric* (routing, no multipliers). This design places both on one
die and demonstrates, on silicon, that they compute the identical map. The fast permutation form
cannot silently drift from the exact result, because the arithmetic form certifies it in place.
"One operator, two faces" is thereby a measured property of the hardware, not a modeling claim.

## Performance and resources (post-route, measured)

| Metric | Co-resident | N=8 alone | Δ (permutation cost) |
|---|---|---|---|
| Timing (WNS) | **+0.038 ns @ 100 MHz — closes** | −0.060 ns | +0.098 ns |
| DSP48E2 | 1024 / 1248 = 82.05% | 82.05% | **0** |
| CLB LUT | 61,439 = 52.46% | 51.88% | +677 |
| CLB Registers | 24,892 = 10.63% | 10.20% | +1,000 |

The entire permutation engine adds **~0.5 % of the fabric and zero multipliers**, and the
combined design **closes timing with positive slack** — better than the arithmetic build alone,
because the permutation is routing-light and eases placement. This is the resource complement
in practice: the two forms use opposite halves of the device.

## Method

Three gates, none skipped: (1) the permutation tick was verified in simulation
(`carrier_holonomy_is_exact`) before committing a build; (2) the co-resident top was confirmed to
elaborate cleanly (memory image baked, zero errors) before place-and-route; (3) the built design
was programmed over JTAG, captured with the on-chip logic analyzer, and cross-certified against an
independent simulation reference. Board bring-up (PS-PL isolation removal + PL clock) as in the
prior silicon runs.

## Artifacts (this folder)

| File | What |
|---|---|
| `CROSS_CERT_RESULT.txt` | the verdict above |
| `scan15_cores.bit` / `scan15_cores.ltx` | bitstream + debug probes |
| `capture_cores.csv` | 1024-sample silicon capture (rd_q, rd_s, perm_label) |
| `compare_coresident.py` | the cross-certification checker |
| `expected_scan15.txt` / `carrier_oracle.json` | sim references (antipode values, σ, antipode map) |
| `sta_cores.rpt` / `util_cores_impl.rpt` | post-route timing + utilization |
| `scan15_top_coresident.sv` / `build_coresident.tcl` | co-resident top + build script |
| `build_cores.out` / `capture_cores.log` | full build + capture logs |

*Silicon and static-timing figures are measurements. The post-route checkpoint
`post_route_cores.dcp` (~113 MB) exceeds common repository file-size limits and is excluded from
the published set; it regenerates from the build script.*
