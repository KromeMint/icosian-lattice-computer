// zpair8.sv -- THE UP/DOWN PAIR. Two counter-rotating arms from ONE seed, plus their sum and
// difference. This is the carrier of  z = A C^k + B C^-k - eps  in its native decomposition:
//   M50 MEASURED  A C^k + B C^-k == (1/2)[ (C^k + C^-k) + s (C^k - C^-k) ]  to 1.570e-16,
//   so THE SUM ARM'S COEFFICIENT IS EXACTLY 1 (free) and ALL the eccentricity rides on ONE
//   constant s multiplying ONE arm. Hence this module emits sum and diff and nothing else:
//   the amplitude is a single downstream multiply, not two.
// ⚑ THE DOWN ARM IS THE SAME MODULE WITH CONJUGATED LITERALS (ztick8_inv), verified to invert
//   the forward tick on 120/120 nodes with an IDENTICAL entry census and the same per-row term
//   counts. Whether that makes it FREE IN LUTs is measured, not inferred.
`default_nettype none
module zpair8 #(parameter int LW = 3) (
    input  var logic clk, rst, en,
    input  var logic signed [LW-1:0]   seed [0:7],
    output var logic signed [LW-1:0]   qu   [0:7],   // C^k
    output var logic signed [LW-1:0]   qd   [0:7],   // C^-k
    output var logic signed [LW:0]     sum  [0:7],   // the free arm
    output var logic signed [LW:0]     diff [0:7],   // the arm s multiplies
    output var logic                   coincide,     // diff == 0: the arms meet
    output var logic                   exact_fail
);
  logic signed [LW-1:0] nu [0:7], nd [0:7];
  logic oku, okd;
  ztick8     #(.LW(LW)) u_up (.v(qu), .o(nu), .exact(oku));
  ztick8_inv #(.LW(LW)) u_dn (.v(qd), .o(nd), .exact(okd));
  always_ff @(posedge clk) begin
    if (rst) begin
      for (int k = 0; k < 8; k++) begin qu[k] <= seed[k]; qd[k] <= seed[k]; end
      exact_fail <= 1'b0;
    end else if (en) begin
      for (int k = 0; k < 8; k++) begin qu[k] <= nu[k]; qd[k] <= nd[k]; end
      if (!oku || !okd) exact_fail <= 1'b1;
    end
  end
  always_comb begin
    coincide = 1'b1;
    for (int k = 0; k < 8; k++) begin
      sum[k]  = (LW+1)'(qu[k]) + (LW+1)'(qd[k]);
      diff[k] = (LW+1)'(qu[k]) - (LW+1)'(qd[k]);
      if (diff[k] != '0) coincide = 1'b0;
    end
  end
endmodule

// ⛔ RESTORE THE DEFAULT. M57: this file's `default_nettype none` LEAKED ACROSS
//   read_verilog and broke the pre-existing golden_mul_cp.sv (bare `input logic`). The old
//   module was never at fault -- MY directive escaped its own file. Scoping it here is the
//   one-line fix, and it touches nothing of his.
`default_nettype wire
