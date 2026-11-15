`timescale 1ns/1ps
// CONTROL FOR THE 0-LUT RESULT. `lag_barrel_const` synthesizes to 0 LUT / 0 FF with 840 inputs and
// 840 outputs. That is the predicted answer (a permutation is pure wiring) -- and it is also exactly
// what "synthesis proved my design away" looks like. A utilization number CANNOT distinguish
// correctly-permuted wires from `sk = s0`. I have five recorded instances of handing synthesis a
// design it could prove away, so this is checked functionally, by the GROUP LAW, not by eyeballing LUTs.
//
// Seed: node i carries the label i, so 0..119 are 120 DISTINCT 7-bit values and any C^k output must
// still be a bijection of {0..119}.
//
// GATES, each with a stated expectation BEFORE the run:
//   T1  K=0  is the identity                      sk == s0
//   T2  K=3  actually moves the state              sk != s0
//   T3  K=15 actually moves the state              sk != s0
//   T4  K=3 and K=15 are DIFFERENT permutations    C^3 != C^15
//   T5  every output is a BIJECTION of {0..119}    no value lost or duplicated
//   T6  THE COMPOSITION LAW: C^5 applied three times == C^15 applied once.
//       This is the load-bearing one. Wiring that is merely "some permutation" fails T6;
//       only a genuine C^k satisfies C^5 . C^5 . C^5 = C^15.
module tb_lag_const;
    localparam int NB = 7;
    logic [120*NB-1:0] s0;
    logic [120*NB-1:0] k0, k3, k15, a5, b5, c5, f30;

    lag_barrel_const #(.NB(NB), .KMAX(16), .K(0))  u_k0  (.s0(s0),  .sk(k0));
    lag_barrel_const #(.NB(NB), .KMAX(16), .K(3))  u_k3  (.s0(s0),  .sk(k3));
    lag_barrel_const #(.NB(NB), .KMAX(16), .K(15)) u_k15 (.s0(s0),  .sk(k15));
    // C^5 three times
    lag_barrel_const #(.NB(NB), .KMAX(16), .K(5))  u_a5  (.s0(s0),  .sk(a5));
    lag_barrel_const #(.NB(NB), .KMAX(16), .K(5))  u_b5  (.s0(a5),  .sk(b5));
    lag_barrel_const #(.NB(NB), .KMAX(16), .K(5))  u_c5  (.s0(b5),  .sk(c5));
    // C^15 twice = C^30. THE decisive gate: the tick's order-30 closure, witnessed through THIS path.
    lag_barrel_const #(.NB(NB), .KMAX(16), .K(15)) u_f30 (.s0(k15), .sk(f30));

    function automatic int bijection_fails(logic [120*NB-1:0] v);
        int seen [0:127]; int bad; int x;
        bad = 0;
        for (int i=0;i<128;i++) seen[i] = 0;
        for (int i=0;i<120;i++) begin
            x = v[i*NB +: NB];
            if (x > 119) bad++;
            else seen[x]++;
        end
        for (int i=0;i<120;i++) if (seen[i] != 1) bad++;
        return bad;
    endfunction

    int fails;
    initial begin
        for (int i=0;i<120;i++) s0[i*NB +: NB] = i[NB-1:0];
        #1;
        fails = 0;

        if (k0 !== s0)            begin fails++; $display("T1 FAIL: K=0 is not the identity"); end
        else                                     $display("T1 PASS: K=0 == s0");

        if (k3 === s0)            begin fails++; $display("T2 FAIL: K=3 did not move the state"); end
        else                                     $display("T2 PASS: K=3 != s0");

        if (k15 === s0)           begin fails++; $display("T3 FAIL: K=15 did not move the state"); end
        else                                     $display("T3 PASS: K=15 != s0");

        if (k3 === k15)           begin fails++; $display("T4 FAIL: C^3 == C^15"); end
        else                                     $display("T4 PASS: C^3 != C^15");

        if (bijection_fails(k3) != 0)  begin fails++; $display("T5 FAIL: C^3 not a bijection (%0d)", bijection_fails(k3)); end
        else if (bijection_fails(k15) != 0) begin fails++; $display("T5 FAIL: C^15 not a bijection (%0d)", bijection_fails(k15)); end
        else                                     $display("T5 PASS: C^3 and C^15 are bijections of {0..119}");

        if (c5 !== k15)           begin fails++; $display("T6 FAIL: C^5.C^5.C^5 != C^15  <-- THE GROUP LAW DOES NOT HOLD"); end
        else                                     $display("T6 PASS: C^5.C^5.C^5 == C^15  (group law holds)");

        if (f30 !== s0)           begin fails++; $display("T7 FAIL: C^15.C^15 != s0  <-- ORDER-30 CLOSURE DOES NOT HOLD"); end
        else                                     $display("T7 PASS: C^15.C^15 == s0   (C^30 = I -- the fold is an involution)");

        $display("tb_lag_const: %s  (%0d failures)", (fails==0)?"ALL PASS":"FAIL", fails);
        $finish;
    end
endmodule
