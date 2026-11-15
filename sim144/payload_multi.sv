`timescale 1ns/1ps
// payload_multi -- N golden_cell6 payload cells, to test whether the per-cell cost HOLDS when
// several are placed together and ROUTED.
//
// The 42-plate payload ceiling in GOLDEN216_MILESTONE is a PROJECTION: 15,358 LUT/cell (one cell,
// OOC synth) x 7 cells. It was never measured as a multi-cell routed build. And TICK_NATIVE §7
// records a case where OOC read 34,575 LUT and place-and-route collapsed it to 17,509 --
// "read the routed artifact, never the synth estimate."
`default_nettype none
module payload_multi #(parameter int NCELL=4, parameter int W=8) (
    input  var logic clk, enable,
    input  var logic [2:0] rd_plate, input var logic [6:0] rd_node,
    input  var logic [3:0] rd_pnode, input var logic [3:0] rd_pword,
    input  var logic pay_we,
    input  var logic [2:0] pay_wplate, input var logic [3:0] pay_wnode,
    input  var logic [3:0] pay_wword, input var logic [W-1:0] pay_wdata,
    output var logic [NCELL*7-1:0] rd_q,
    output var logic [NCELL*W-1:0] pay_q
);
  genvar c;
  generate for (c = 0; c < NCELL; c++) begin : cells
    golden_cell6 #(.W(W), .NB(7), .NP(6), .CID(c), .NSEAM(12)) u (
      .clk(clk), .enable(enable),
      .rd_plate(rd_plate), .rd_node(rd_node), .rd_q(rd_q[c*7 +: 7]),
      .rd_pnode(rd_pnode), .rd_pword(rd_pword), .pay_q(pay_q[c*W +: W]),
      .pay_we(pay_we), .pay_wplate(pay_wplate), .pay_wnode(pay_wnode),
      .pay_wword(pay_wword), .pay_wdata(pay_wdata));
  end endgenerate
endmodule
`default_nettype wire
