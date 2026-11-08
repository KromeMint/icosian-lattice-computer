# M23: the causal field applied to force -- the contact term now has RANGE

> ⛔ **THIS FILE WAS WRITTEN AT `080907Z`, AFTER THE FACT.** The milestone existed only as a
> commit message (`902b1fc`) until now — a gap against the standing discipline that every
> milestone is a `.md` on disk, not just a commit body. The filename carries `approx` because
> the work predates this write-up by minutes and I will not invent a precise stamp for it.
> See [`DTG-CORRECTIONS.md`](../DTG-CORRECTIONS.md).

Commit: `902b1fc`

```
CO 080900Z: "we have a very different set and perspective to use for the orbit,
force, gravity, and interaction/drag etc... Don't forget, we have an entire
up/down inversion that can be used as well."

THE RESULT THAT CONTRADICTS MY OWN PRIOR BULLET, FIRST: M20/M21 recorded, as an
honest NOT-CLAIMED, "the deficit field is a CONTACT TERM -- an angular injection
moves the 30 edges touching the source and EXACTLY ZERO beyond. It has no range."
MEASURED: the separation form reaches EVERY other node, graded over EIGHT exact
shells. 12 -> 119 nodes, 9.92x.
    cos    +phi/2  +1/2  +(phi-1)/2   0   -(phi-1)/2  -1/2  -phi/2   -1
    nodes      12    20          12   30          12    20      12    1

cos(SEPARATION) IS EXACTLY THE ICOSAHEDRAL ALPHABET, all 7,140 pairs:
2phi, 2, 2(phi-1), 0, -2(phi-1), -2, -2phi, -4 over |q|^2=4 gives
phi/2, 1/2, (phi-1)/2, 0, -(phi-1)/2, -1/2, -phi/2, -1, plus the self-product 1.
NINE values, and it is the real limb pair of (seed^-1 . q) -- FREE.
CONTROL: a non-carrier vector gives 8 of 9 products OUTSIDE the alphabet.

|dr|^2 = phi^(2m1) + phi^(2m2) - 2 phi^(m1+m2) c is EXACT in Z[phi] -- two
exponent doublings, one add, one alphabet multiply, two adds. No new primitive,
no DSP, no table. Matched the float evaluation to 2.8e-15 relative.

⛔ AND THE LIMIT, STATED NOT HIDDEN: 1/|dr|^2 is in Z[phi] only when N(x)=a^2+ab-b^2
is a unit -- MEASURED 12 of 98 = 12.2% across unequal radii. So the TWO-BODY
inverse square is NOT free and I do not claim it. What IS free is the central law
already on record: K(r) = K_native * phi^(-2m), where 1/r^2 is an exponent
NEGATION, two adds.
⇒ AND THAT 12.2% WAS THE WRONG CUT, CORRECTED IN THE SAME SCRIPT: AT EQUAL RADIUS
  |dr|^2 = 2-2cos takes EIGHT exact values, so 1/|dr|^2 is a per-shell CONSTANT --
  eight literals, zero cost. THE RADIAL SPREAD IS WHAT COSTS, NOT THE ANGLE.

⛔⛔ MY OWN SCALE ERROR, AGAIN, AND IT IS LOGGED: P1 first "FAILED" on 5 of 9
values because I divided the inner product by 2. <q,q> on the carrier is (4,0)=4,
so |q|=2 and cos = <>/4. My record says it verbatim -- "WHEN A CARRIER TEST
RETURNS EMPTY, CHECK THE SCALE BEFORE BELIEVING THE ABSENCE" -- the same error as
looking for the identity at (1,0,0,0) when the packets put it at (2,0). The script
now MEASURES |q|^2 and gates on it being uniform, so the scale cannot be wrong
silently again.

PROPAGATION: diameter 5, ord(C)=30 => 6 carrier crossings per revolution, and the
retardation is a CONSTANT per node so the retarded-vs-instantaneous difference is
bounded and does not accumulate.
⛔ BUT IT IS A CARRIER PROPERTY, NOT A PHYSICAL SPEED. Naively equating one tick to
one orbital phase step puts the worst-node delay at 16.7% of a revolution --
absurd for gravity, where real light-time at 7,000 km is 0.023 s. Mapping it to a
speed needs the length/time calibration I do not have. NO retarded-orbit figure is
produced off an uncalibrated speed.

THE DOWN ARM: g5bar q g6bar == C^-1 on 120/120 is on record; C and C^-1 verified
mutual inverses on all 120 here. The residual needs no stored reference --
rtl/dipole_cert.sv already computes it with "no reference arm, no stored copy".

NOT ESTABLISHED: whether the graded law reproduces a MEASURED potential (this is
a structural result about reach, not a physics validation) · the propagation speed
as physics · nothing here is synthesised, routed or on silicon.

Co-Authored-By: Claude Opus 5 (1M context) <noreply@anthropic.com>

```
