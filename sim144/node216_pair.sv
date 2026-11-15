`timescale 1ns/1ps
// node216_pair -- 108 forward + 108 inverse, NODE coordinates, ALL state in flip-flops.
// Matches the routed icosian216_top's choice of LUT-as-Memory ~= 0: every node stays an
// individually visible permutative state, which is what coresidency requires.
`default_nettype none
module node216_pair #(parameter int NP=108, parameter int NB=7) (
    input  var logic clk, enable,
    input  var logic [3:0] inj_en,
    input  var logic [4*NB-1:0] inj_val,
    output var logic [NP*8*NB-1:0] tap_fwd, tap_inv,
    output var logic [NP*120*NB-1:0] st_fwd, st_inv);
  node216_fwd #(.NP(NP),.NB(NB)) u_f (.clk(clk),.enable(enable),
      .inj_en(inj_en),.inj_val(inj_val),.tap(tap_fwd),.state_o(st_fwd));
  node216_inv #(.NP(NP),.NB(NB)) u_i (.clk(clk),.enable(enable),
      .inj_en(inj_en),.inj_val(inj_val),.tap(tap_inv),.state_o(st_inv));
endmodule
`default_nettype wire
