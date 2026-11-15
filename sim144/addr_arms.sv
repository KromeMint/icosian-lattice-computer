// ============================================================================
// addr_arms.sv -- ISOLATE THE COST OF ONE VARIABLE ADDRESS, with no pruning risk.
//
// Why this and not golden_cell6: every fixed-tap variant of the payload cell also
// PRUNED (FF 0.52, 0.61, 0.84 of the original), because a payload word driven only
// by an involution from a known seed is a 2-constant sequence and folds even when
// exposed. So the delta there is bounded, not measured.
//
// node216_fwd CIRCULATES (order 30, verified) and already exposes all state, so it
// cannot degenerate. Arm B instantiates arm A UNCHANGED and adds one variable-address
// read on top. The LUT delta is therefore the DECODER ALONE, and the FF delta is
// exactly the two 7-bit pipeline registers I add (14 bits, computable in advance).
// ============================================================================
`default_nettype none

module addr_arm_fixed #(parameter int NP=6, parameter int NB=7) (
    input  var logic clk, enable,
    input  var logic [3:0] inj_en,
    input  var logic [4*NB-1:0] inj_val,
    output var logic [NP*8*NB-1:0] tap,
    output var logic [NP*120*NB-1:0] state_o);
  node216_fwd #(.NP(NP), .NB(NB)) u (.clk(clk), .enable(enable), .inj_en(inj_en),
      .inj_val(inj_val), .tap(tap), .state_o(state_o));
endmodule

module addr_arm_variable #(parameter int NP=6, parameter int NB=7) (
    input  var logic clk, enable,
    input  var logic [3:0] inj_en,
    input  var logic [4*NB-1:0] inj_val,
    output var logic [NP*8*NB-1:0] tap,
    output var logic [NP*120*NB-1:0] state_o,
    // the only difference: ONE runtime-selectable read across all NP*120 nodes
    input  var logic [2:0] rd_plate,
    input  var logic [6:0] rd_node,
    output var logic [NB-1:0] rd_q);
  logic [NP*120*NB-1:0] st;
  node216_fwd #(.NP(NP), .NB(NB)) u (.clk(clk), .enable(enable), .inj_en(inj_en),
      .inj_val(inj_val), .tap(tap), .state_o(st));
  assign state_o = st;

  logic [NB-1:0] pw [0:NP-1];
  genvar gp;
  generate for (gp=0; gp<NP; gp=gp+1) begin: rdp
    logic [NB-1:0] w;
    always_comb begin
      w = '0;
      for (int k=0; k<120; k=k+1) if (rd_node == k[6:0]) w = st[(gp*120+k)*NB +: NB];
    end
    logic [NB-1:0] r; always_ff @(posedge clk) r <= w; assign pw[gp] = r;
  end endgenerate
  logic [NB-1:0] sel;
  always_comb begin
    sel = '0;
    for (int q=0; q<NP; q=q+1) if (rd_plate == q[2:0]) sel = pw[q];
  end
  always_ff @(posedge clk) rd_q <= sel;
endmodule

`default_nettype wire
