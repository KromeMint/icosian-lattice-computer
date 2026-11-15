`timescale 1ns/1ps
// node240_pair -- 120 forward + 120 inverse = 240 plates = 20 engines. The 216 was a rung.
// FF ceiling on a KV260 is 276 plates (23 engines, 98.98%); this tests routing at 86.1%.
`default_nettype none
module node240_pair #(parameter int NP=120, parameter int NB=7) (
    input  var logic clk, enable,
    input  var logic [3:0] inj_en,
    input  var logic [4*NB-1:0] inj_val,
    output var logic [NP*8*NB-1:0] tap_fwd, tap_inv,
    output var logic [NP*120*NB-1:0] st_fwd, st_inv);
  node240_fwd #(.NP(NP),.NB(NB)) u_f (.clk(clk),.enable(enable),.inj_en(inj_en),.inj_val(inj_val),.tap(tap_fwd),.state_o(st_fwd));
  node240_inv #(.NP(NP),.NB(NB)) u_i (.clk(clk),.enable(enable),.inj_en(inj_en),.inj_val(inj_val),.tap(tap_inv),.state_o(st_inv));
endmodule
`default_nettype wire
