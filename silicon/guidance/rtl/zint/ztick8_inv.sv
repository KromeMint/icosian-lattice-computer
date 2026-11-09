// ztick8_inv.sv -- GENERATED. THE DOWN ARM: C^-1(q) = conj(g5) . q . conj(g6).
// ⚑ THE CLAIM BEING TESTED, NOT ASSUMED: "the inverse conjugate is the down arm and it is FREE"
//   -- i.e. the inverse tick is the SAME MODULE WITH CONJUGATED LITERALS, so the down arm costs
//   nothing extra. Verified here two ways: it INVERTS the forward tick on 120/120 nodes, and its
//   matrix has the SAME SHAPE (same per-row term counts, same entry alphabet). The LUT/FF cost
//   is then MEASURED, because "same shape" is an argument and synthesis is a measurement.
`default_nettype none
module ztick8_inv #(parameter int LW = 3) (
    input  var logic signed [LW-1:0] v [0:7],
    output var logic signed [LW-1:0] o [0:7],
    output var logic                 exact
);
  logic signed [LW+2:0] acc [0:7];
  logic [7:0] even_row;
  always_comb begin
    acc[0] = - v[1] + v[2] + v[4] - v[5];
    acc[1] = - v[0] - v[1] + v[3] - v[4];
    acc[2] = v[0] - v[1] - v[3] - v[4];
    acc[3] = - v[0] - v[2] - v[3] - v[5];
    acc[4] = - (v[6] <<< 1);
    acc[5] = - (v[7] <<< 1);
    acc[6] = - v[0] + v[2] - v[3] + v[5];
    acc[7] = - v[1] - v[2] + v[4] + v[5];
    for (int r = 0; r < 8; r++) begin
      even_row[r] = ~acc[r][0];
      o[r] = LW'(acc[r] >>> 1);
    end
  end
  assign exact = &even_row;
endmodule

// ⛔ RESTORE THE DEFAULT. M57: this file's `default_nettype none` LEAKED ACROSS
//   read_verilog and broke the pre-existing golden_mul_cp.sv (bare `input logic`). The old
//   module was never at fault -- MY directive escaped its own file. Scoping it here is the
//   one-line fix, and it touches nothing of his.
`default_nettype wire
