`timescale 1ns/1ps
// full_machine4 -- THE COMBINED BUILD WITH THE ADDRESSING REMOVED FROM THE PAYLOAD.
// Identical to full_machine3 (156 label plates = 13 engines + 6 payload cells + 1 coupling
// layer) except the payload is `payload_multi_na`: fixed taps, full state exposure, one
// 9-word injection port per cell, NO decoders.
//
// MEASURED going in:  payload_multi    14,442 LUT/cell in context (decoder partly amortised)
//                     payload_multi_na  6,748 LUT/cell, 40,488 for 6, ratio 1.000, SRL 0
// full_machine3 routed at 93,639 LUT (79.95%) / 196,854 FF (84.04%) / 122.9 MHz / LL 5,
// critical path u_pay/cells[5]/sq_reg -> rdp[2].r_reg, 91% route / 9% logic -- i.e. THROUGH
// THE VARIABLE-ADDRESS MUX THAT THIS BUILD DELETES.
`default_nettype none
module full_machine5 #(parameter int NP=78, parameter int NB=7, parameter int W=8, parameter int NC=6) (
    input  var logic clk, enable,
    input  var logic [3:0] inj_en,
    input  var logic [4*NB-1:0] inj_val,
    // payload: enable + 9 words per cell. No address of any kind.
    input  var logic [NC-1:0] pay_we,
    input  var logic [NC*9*W-1:0] pay_wdata,
    // coupling-layer ports
    input  var logic cl_rst, cl_fwd, cl_step, cl_load,
    input  var logic [120*2*16-1:0] cl_x,
    output var logic [NP*8*NB-1:0] tap_fwd, tap_inv,
    output var logic [NC*6*7-1:0] rd_q,
    output var logic [NC*12*W-1:0] pay_q,
    output var logic [NC-1:0] ovf,
    output var logic [120*2*16-1:0] cl_y,
    output var logic [NP*120*NB-1:0] st_lf, st_li,
    output var logic [NC*6*120*7-1:0] pst,
    output var logic [NC*6*12*9*W-1:0] ppst
);
  node156_fwd #(.NP(NP),.NB(NB)) u_lf (.clk,.enable,.inj_en,.inj_val,.tap(tap_fwd),.state_o(st_lf));
  node156_inv #(.NP(NP),.NB(NB)) u_li (.clk,.enable,.inj_en,.inj_val,.tap(tap_inv),.state_o(st_li));
  payload_multi_na_p2 #(.NCELL(NC),.W(W)) u_pay (.clk,.enable,.pay_we,.pay_wdata,
      .rd_q,.pay_q,.ovf,.state_o(pst),.pstate_o(ppst));
  coupling_layer #(.W(16)) u_cl (.clk,.rst(cl_rst),.fwd(cl_fwd),.step(cl_step),.load(cl_load),
      .x_in(cl_x),.y_out(cl_y));
endmodule
`default_nettype wire
