// payload_multi_na_p2 -- 2-stage ovf reduction.
// payload_multi_na -- N payload cells with NO ADDRESSING. Companion to payload_multi,
// which broadcasts rd_plate/rd_node to every cell and therefore AMORTISES the decoder
// (14,442 LUT/cell in context vs 16,649 standalone). This version has no address to
// share, so it should show no such discount -- and no SRL, since every bit is exposed.
`default_nettype none
module payload_multi_na_p2 #(parameter int NCELL=6, parameter int W=8) (
    input  var logic clk, enable,
    input  var logic [NCELL-1:0] pay_we,
    input  var logic [NCELL*9*W-1:0] pay_wdata,
    output var logic [NCELL*6*7-1:0]  rd_q,
    output var logic [NCELL*12*W-1:0] pay_q,
    output var logic [NCELL-1:0] ovf,
    output var logic [NCELL*6*120*7-1:0]  state_o,
    output var logic [NCELL*6*12*9*W-1:0] pstate_o);
  genvar c;
  generate for (c=0; c<NCELL; c=c+1) begin: cells
    golden_cell6_circ_obs_p2 #(.W(W), .NB(7), .NP(6), .CID(c), .NSEAM(12)) u (
        .clk(clk), .enable(enable),
        .pay_we(pay_we[c]), .pay_wdata(pay_wdata[c*9*W +: 9*W]),
        .rd_q(rd_q[c*6*7 +: 6*7]), .pay_q(pay_q[c*12*W +: 12*W]), .ovf(ovf[c]),
        .state_o(state_o[c*6*120*7 +: 6*120*7]),
        .pstate_o(pstate_o[c*6*12*9*W +: 6*12*9*W]));
  end endgenerate
endmodule
`default_nettype wire
