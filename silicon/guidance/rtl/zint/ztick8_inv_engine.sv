// the DOWN arm alone, same shape as ztick8_engine, so the two can be compared like-for-like.
`default_nettype none
module ztick8_inv_engine #(parameter int LW = 3) (
    input  var logic clk, rst, en,
    input  var logic signed [LW-1:0] seed [0:7],
    output var logic signed [LW-1:0] q    [0:7],
    output var logic                 exact_fail
);
  logic signed [LW-1:0] nxt [0:7];
  logic ok;
  ztick8_inv #(.LW(LW)) u (.v(q), .o(nxt), .exact(ok));
  always_ff @(posedge clk) begin
    if (rst) begin
      for (int k = 0; k < 8; k++) q[k] <= seed[k];
      exact_fail <= 1'b0;
    end else if (en) begin
      for (int k = 0; k < 8; k++) q[k] <= nxt[k];
      if (!ok) exact_fail <= 1'b1;
    end
  end
endmodule

// ⛔ RESTORE THE DEFAULT. M57: this file's `default_nettype none` LEAKED ACROSS
//   read_verilog and broke the pre-existing golden_mul_cp.sv (bare `input logic`). The old
//   module was never at fault -- MY directive escaped its own file. Scoping it here is the
//   one-line fix, and it touches nothing of his.
`default_nettype wire
