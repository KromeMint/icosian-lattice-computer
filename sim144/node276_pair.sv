`timescale 1ns/1ps
// node276_pair -- 276 plates = 23 engines = THE FF CEILING on a KV260 (231,840 FF = 98.98%).
// 216 routed at 77.46% / 590 MHz / 32 LUT; 240 at 86.07% / 573 MHz / 32 LUT (logic FLAT in plates).
`default_nettype none
module node276_pair #(parameter int NP=138, parameter int NB=7) (
    input  var logic clk, enable,
    input  var logic [3:0] inj_en,
    input  var logic [4*NB-1:0] inj_val,
    output var logic [NP*8*NB-1:0] tap_fwd, tap_inv,
    output var logic [NP*120*NB-1:0] st_fwd, st_inv);
  node276_fwd #(.NP(NP),.NB(NB)) u_f (.clk(clk),.enable(enable),.inj_en(inj_en),.inj_val(inj_val),.tap(tap_fwd),.state_o(st_fwd));
  node276_inv #(.NP(NP),.NB(NB)) u_i (.clk(clk),.enable(enable),.inj_en(inj_en),.inj_val(inj_val),.tap(tap_inv),.state_o(st_inv));
endmodule
`default_nettype wire
