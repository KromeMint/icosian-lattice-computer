# IAM V15 — phase-gated H6 service reports

New research prototype based on V14's historical registration. Run `python phase_v15.py` and `python portal_opt_v15.py` in the standalone archive. In the repository, include V14 through V4 sibling directories in PYTHONPATH. Earlier files unchanged.

## Timing and model

For each V14 receiver-to-source service route a -> F^h(a)=b, recover the phases p and q of the two endpoints on the registered H30 orbits. Check both portals against every phase (480 checks). At simultaneous unshifted physical clock registration, an ideal word launched at p reaches the egress portal after h and waits (q-p-h) mod 30 for the compute clock. Physical phases are separate from logical commit tags. Logical commits are still event-driven.

A modeled report has 53 bits: 7 seat bits, two 8-bit golden limbs and 30 occupancy bits. The identified link supplies context; no framing or error-detection overhead is included. A frame occupies its distinct fiber for ceil(53/bus)+h model ticks, with no pipelining. Launch only at the registered ingress phase modulo 30. An extra random 1..8 tick downstream delay and delayed duplicate model precede delivery at the next registered egress phase. The host simulates serialization duration, not individual bit shifts. Downstream holding and duplicate storage are abstract events; the implementation does not establish a physical finite egress buffer, cross-fiber data/service arbitration, atomic clock-domain crossing or physical RTL timing. It also uses abstract orthogonal data transport and unbounded Python payload limbs.

Periodic mode attempts a report at every available portal passage. Dirty mode attempts a report when the complete current snapshot differs from the last attempted snapshot, or after 120 ticks without a report. A dropped snapshot still updates the local last-attempt state, hence refresh remains necessary. Both modes stop only when the test harness is done. They do not eliminate idle refresh in physical service. Same workload seeds do not imply identical random loss traces. All runs have a 300-tick report blackout, 40 commits per lane and cross the temporal wrap. Intact reports, bounded causal lifetime and eventual communication assumed, no reset or permanent loss guarantee.

## Actual execution results

See results_v15.txt: ten simulations, 1600 exact commits, 3200 unique values and released credits; all sender and receiver storage drained. The eight 8-bit-channel runs use 4066 periodic reports versus 2614 dirty reports (35.71% reduction); dirty increases high-loss completion latency. Two 1-bit-channel runs show increased dirty report count, 384 versus 426, but reduced payload attempts, 582 versus 499. No claim of universal throughput gain or measured silicon bandwidth.

## Phase-aware portal choice

V14 chose distinct fibers minimizing sum of forward hops. For the eight-bit model, enumerate every historical portal pair on every eligible fiber and h=1..5. Define cost as sum of ingress-to-egress elapsed times for each of the eight equally weighted extra delays, including serialization and phase waiting. Keep the best candidate per fiber per directed service connection (valid because only fiber uniqueness couples choices). Exact branch-and-bound minimizes total additive cost over distinct fibers, using the sum of unconstrained per-link minima as a lower bound. Fixed clock phase origins and V14 ring topology are retained. The solution increases summed forward hops from 12 to 22 but lowers mean modeled elapsed report time from 26.53125 to 22.6875 ticks, 14.49%. This is an optimum for the stated cost and constraints, not a global optimum over clock registrations, serialization widths, physical contention or traffic distributions. Four additional periodic-mode simulations pass 640 commits and 1280 credit releases. Completion ticks improve in these matched-workload trials, with different random draw sequences; total service-fiber busy time increases in three of four. See portal_results_v15.txt.

Next: assess alternative phase registrations and physical link budgets, then design bounded ingress/egress state and verify RTL before claiming device-level savings.
