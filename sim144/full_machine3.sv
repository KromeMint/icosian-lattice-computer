`timescale 1ns/1ps
// full_machine3 -- THE COMBINED BUILD, routed together for the first time.
// 192 label plates (16 engines) + 6 payload cells (36 plates) + 1 coupling layer.
// Every combined figure I have quoted was a SUM of three separately-routed measurements; the
// 276-plate run showed Logic Levels go 0 -> 1 at 99% register occupancy, so routing all three
// at once is the untested case. Projected: LUT 80.1% / FF 96.9%.
`default_nettype none
module full_machine3 #(parameter int NP=78, parameter int NB=7, parameter int W=8, parameter int NC=6) (
    input  var logic clk, enable,
    input  var logic [3:0] inj_en,
    input  var logic [4*NB-1:0] inj_val,
    // payload ports
    input  var logic [2:0] rd_plate, input var logic [6:0] rd_node,
    input  var logic [3:0] rd_pnode, input var logic [3:0] rd_pword,
    input  var logic pay_we, input var logic [2:0] pay_wplate,
    input  var logic [3:0] pay_wnode, input var logic [3:0] pay_wword,
    input  var logic [W-1:0] pay_wdata,
    // coupling-layer ports
    input  var logic cl_rst, cl_fwd, cl_step, cl_load,
    input  var logic [120*2*16-1:0] cl_x,
    output var logic [NP*8*NB-1:0] tap_fwd, tap_inv,
    output var logic [NC*7-1:0] rd_q,
    output var logic [NC*W-1:0] pay_q,
    output var logic [120*2*16-1:0] cl_y,
    output var logic [NP*120*NB-1:0] st_lf, st_li
);
  node156_fwd #(.NP(NP),.NB(NB)) u_lf (.clk,.enable,.inj_en,.inj_val,.tap(tap_fwd),.state_o(st_lf));
  node156_inv #(.NP(NP),.NB(NB)) u_li (.clk,.enable,.inj_en,.inj_val,.tap(tap_inv),.state_o(st_li));
  payload_multi #(.NCELL(NC),.W(W)) u_pay (.clk,.enable,.rd_plate,.rd_node,.rd_pnode,.rd_pword,
      .pay_we,.pay_wplate,.pay_wnode,.pay_wword,.pay_wdata,.rd_q,.pay_q);
  coupling_layer #(.W(16)) u_cl (.clk,.rst(cl_rst),.fwd(cl_fwd),.step(cl_step),.load(cl_load),
      .x_in(cl_x),.y_out(cl_y));
endmodule
`default_nettype wire
