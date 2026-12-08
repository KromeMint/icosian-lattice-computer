# Fresh blind 264-bit benchmark certificate

This is a separate scale-up of the existing compiled dual wedge collector, not a blind residual-product inversion or a benchmark of the new block-bound implementation.

Input: only N and public solver configuration, generated with the fixed seed in the private benchmark harness. The factors were used only after the run for independent verification. Eight worker threads. Single run; 289.661 s engine, 290.324 s process wall. No arbitrary wall cutoff; finite maximum 1,000,000 polynomial families.

    N = 22073290613152560520646830473819667974745831878912834049653719049501533068346879
    p = 4566298976504062114860211002970774456217
    q = 4833956498847513523979883106779748768087

N has 264 bits and both factors have 132 bits. Exact multiplication and independent primality checks passed. Congruence witness:

    X = 19326341603112482977129754346893303973792161494368880470665169845806897227190164
    Y = 10068623391117032637094798486651441452210373898366771747095140039413490441398843
    (X^2 - Y^2) mod N = 0
    gcd(X-Y,N) = 4566298976504062114860211002970774456217
    gcd(X+Y,N) = 4833956498847513523979883106779748768087

Configurations (multiplier, factor base bound, halfinterval, LP scale, polynomial cap, doubleLP, method, workers):

    ['1', '1000000', '65536', '24', '1000000', '1', '4', '8']

Raw log result:

    RESULT FACTOR 4566298976504062114860211002970774456217 289.661 polys 518629 fb 39072 raw 318891 smooth 11540 single 85436 double 221914 cycles 27220 closed 38760 candidates 3356155 deps 1 accepted 318891 duplicates 0 kernelhits 0 familydups 0 stdfamilies 518629 wedgefamilies 0 stdaccepted 318891 wedgeaccepted 0

This exceeds the prior 256-bit blind benchmark by eight bits, but is not evidence of improved asymptotic factoring complexity or a few-second blind 256-bit solver. The collection uses the earlier compiled standard multipolynomial relation families; no independent wedge-specific families were accepted. The separately tested block-bound filter is not part of this run.
