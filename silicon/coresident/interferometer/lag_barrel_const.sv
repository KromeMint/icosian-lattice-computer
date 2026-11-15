// LAG primitive with k AS A COMPILE-TIME PARAMETER instead of a runtime port.
//
// WHY. `lag_barrel` measures 1,680 LUT / 0 FF / 0 DSP standalone on 840 bits (120 nodes x NB=7).
// 1,680 / 840 = EXACTLY 2.00 LUT per bit, which is what a 16:1 mux costs in two LUT6 levels. The
// 15-stage carrier_perm_comb chain is a PERMUTATION -- pure wiring, 0 LUT. So the hypothesis is that
// essentially the entire 1,680 is `assign sk = tap[k]`, the k-select mux, and none of it is the lag.
//
// PREDICTION, STATED BEFORE THE RUN: with k a parameter, `assign sk = tap[K]` folds to a wire and
// this costs ~0 LUT. Standing rule, now confirmed twice elsewhere in this watch: a constant is only
// free as a LITERAL IN THE SOURCE -- a parameterised INDEX cost 48 DSP where the literal folded to 0.
// FALSIFIER: if a parameterised k still costs >100 LUT, the permute chain is NOT free, and THAT would
// be the far more important finding.
//
// ⛔ ONE VARIABLE. K=15 is the default on purpose: at K=15 ALL FIFTEEN chain stages are still present,
//    so the only difference from `lag_barrel` is port-k vs parameter-k. A smaller K would also prune
//    15-K stages and confound "the mux went away" with "stages went away". K=3 is synthesized as a
//    SECOND, SEPARATE point precisely to test whether stage count costs anything at all.
//
// ⚑ WHAT THE ANSWER MEANS ARCHITECTURALLY. The tick already advances the state by C every cycle, so
//   C^k of a PAST state is free by waiting -- "the tick IS the shift; the operand is the lag." What
//   lag_barrel actually buys is SIMULTANEITY: s0 and C^k(s0) in the SAME cycle, which is what a
//   one-shot fringe measurement needs. If fixed-k costs 0 LUT, then a BANK of N fixed lags is free and
//   only a runtime-dialable knob costs anything -- which is the cheapest possible form of the
//   "N narrow-verdict banks" scaling axis.
module lag_barrel_const #(parameter int NB = 7, parameter int KMAX = 16, parameter int K = 15) (
    input  logic [120*NB-1:0] s0,
    output logic [120*NB-1:0] sk
);
    logic [120*NB-1:0] tap [0:KMAX-1];
    assign tap[0] = s0;
    genvar i;
    generate
        for (i=1; i<KMAX; i=i+1) begin : chain
            carrier_perm_comb #(.NB(NB)) u (.state_in(tap[i-1]), .nxt(tap[i]));
        end
    endgenerate
    assign sk = tap[K];
endmodule

// K=3 point: fewer chain stages. If this is also ~0 LUT, stages cost nothing and the mux was the
// whole bill. Separate module so both appear in one synth sweep without a parameter override.
module lag_barrel_const_k3 #(parameter int NB = 7) (
    input  logic [120*NB-1:0] s0,
    output logic [120*NB-1:0] sk
);
    lag_barrel_const #(.NB(NB), .KMAX(16), .K(3)) u (.s0(s0), .sk(sk));
endmodule
