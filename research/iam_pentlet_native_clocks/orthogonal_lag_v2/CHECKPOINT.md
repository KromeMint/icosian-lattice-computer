# IAM orthogonal lag integration — v2 checkpoint
December 9–10, 2026. Research prototype, not production RTL.

## Construction
The exact 120 unit icosians use doubled coordinates in Z[phi], phi²=phi+1. C(q)=g5 q g6 has four signed 30-cycles in the independent reference model. For orthogonal hops a -> w -> b, r=a^-1 w and s=w^-1 b are pure imaginary units, rs=q=a^-1 b, sr=q^-1, and the group commutator is q². All 108,000 two-hop walks were checked in the preceding reference work.

Accumulate H'=Hq and K'=Kq², using a registered fixed or counter-moving reference. For a period-30 factor stream, the exact joint period of the base seat and accumulator channels is 30*lcm(ord(M_j)), where M_j is the ordered 30-factor product. No integer epoch or carry-triggered service wheel is required, but each accumulator is additional stored group state.

Fixed orthogonal reference model IDs (116,117) give periods [900,900,300,900]. The third lane can use a counter-moving reference, a_n=C^n a0 while b_n=C^-n b0, to supply a missing order-three cycle product; 30/120 initial reference choices work for that lane. With the chosen initial reference ID 2, all four lanes have period 900 and two accumulator states each. The numeric IDs are from the independent exact model, not a committed ROM crosswalk.

The decoder compares emitted and current source snapshots; it computes the residual base phase then applies cycle products to identify age in [0,899]. The historical H3-carry vertex with signed H180 distinguishes all 1080 recorded labels, but this is not a native order-1080 vertex permutation. The conjugate mirror alone adds no independent temporal state.

## Four-lane transport
(A,B,C,D)=(S,T,S-T,S+T). With injection dP the update is (D+dP, B+C+dP, B, D+A+2dP). Transport raw quaternion payloads through actual orthogonal intermediate frames without normalization. B+C=A. Test widths 16,127,521,2048 bits per integer limb; 120 generations per width, six messages each.

## Prior v2 execution log (reported in delivered archive)
- 7,600 state/lag checks; 4,000 whole-period alias controls.
- 2,880 exact quaternion route transfers, 1,920 lane checks; zero helper observations.
- Max lag 899; output maximum limb widths 101,210,606,2133.
- First-order cycle-product census over 14,400 reference/seed pairs: orders 1,2,6,10 each 3,600.
- Second-order census: orders 2:2700, 3:3600, 5:8100.
- Historical trace counts: carried vertex 30; plus conjugate mirror 30; plus golden coefficient state 90; plus signed H90 972; plus signed H180 1080.

## Boundaries
900-tick alias is real. Calibrated source registration, common event timeline, host generation barrier and one outstanding message per dependency remain. No autonomous arbitration, hardware timing, RTL synthesis, or physical field equivalence is claimed. Static multiplication/orthogonality tables are reference-model candidates, not a demonstrated RAM-free implementation. The delivered local archive IAM_Orthogonal_Lag_Build_v2.zip includes the full Python source, historical CSV and execution log; this checkpoint is a text summary, not the archive itself.

Next: independently test whether conjugate/shadow operations and golden radial lift extend the period, without silently treating deterministic mirrors as independently writable memory.
