`timescale 1ns/1ps
// orbit216_pair -- the 216 in ORBIT coordinates: 108 forward + 108 inverse.
// Both rings PROVEN equivalent to the shipped gen_dual_ring permutation (12,960/12,960 each,
// with a control at 10,368/12,960).
//
// ⚑ WHAT THE READOUT IS, AND WHY IT IS 4 TAPS AND NOT 120:
//   the compute is <read| U^t |inject> -- an interferometer. We do not read the STATE out, we
//   read WHERE THE TWO ARMS RE-MEET. So the gate on this build is the FRINGE at the taps, not
//   the flip-flop count. Utilization is a COST number; the fringe is the CORRECTNESS number.
// ⚑ the seed is the RESET VALUE (identity labelling, generated) -- 0 logic. A load mux would be
//   one 2:1 per bit = 90,720 LUT for the pair, which is what made ring216_pair 108.45%.
`default_nettype none
module orbit216_pair #(parameter int NP=108, parameter int NB=7) (
    input  var logic clk, enable,
    input  var logic [3:0] inj_en,
    input  var logic [4*NB-1:0] inj_val,
    output var logic [NP*8*NB-1:0] tap_fwd, tap_inv,
    output var logic [NB-1:0] ser_fwd, ser_inv);
  orbit216_fwd #(.NP(NP),.NB(NB)) u_f (.clk(clk),.enable(enable),
      .inj_en(inj_en),.inj_val(inj_val),.tap(tap_fwd),.ser_out(ser_fwd));
  orbit216_inv #(.NP(NP),.NB(NB)) u_i (.clk(clk),.enable(enable),
      .inj_en(inj_en),.inj_val(inj_val),.tap(tap_inv),.ser_out(ser_inv));
endmodule
`default_nettype wire
