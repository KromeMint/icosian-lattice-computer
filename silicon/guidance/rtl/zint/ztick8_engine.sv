// ztick8_engine.sv -- the MINIMAL ORBIT ENGINE: the state register plus one tick, feeding back.
// ⛔ This is the thing the retracted native_tick.sv could not be: it runs indefinitely, because
//   the exact >>> 2 cancels the x4 the two-sided product introduces. Verified in sim over a
//   FULL revolution (C^30 == identity, C^15 == antipode, limbs stay in [-2,2]).
// ⚑ `exact_fail` is sticky: if any tick's /2 were ever inexact the engine says so permanently
//   rather than quietly truncating. A datapath that can round silently is not exact.
`default_nettype none
module ztick8_engine #(parameter int LW = 3) (
    input  var logic clk, rst, en,
    input  var logic signed [LW-1:0] seed [0:7],
    output var logic signed [LW-1:0] q    [0:7],
    output var logic                 exact_fail
);
  logic signed [LW-1:0] nxt [0:7];
  logic ok;
  ztick8 #(.LW(LW)) u (.v(q), .o(nxt), .exact(ok));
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
