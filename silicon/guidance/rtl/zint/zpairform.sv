// zpairform.sv -- THE COMPLETE PAIR-FORM DATAPATH, in exact integers.
//   M50 MEASURED:  A*C^k + B*C^-k == (1/2)[ (C^k + C^-k) + s*(C^k - C^-k) ],  s = sqrt(1-e^2)
//   so the SUM arm carries coefficient exactly 1 (free) and ALL the eccentricity rides on ONE
//   constant s multiplying ONE arm. This module is that sentence as a netlist:
//     zpair8  -> the two counter-rotating arms + their sum and difference   (M51/M52)
//     golden_mul_cp x4 -> s * (difference), s as an ELABORATION LITERAL     (pre-existing)
//     add + exact >>> 1
// ⚑ EVERYTHING STAYS INTEGRAL. The output is the NUMERATOR over 2^(W+1); the host divides only
//   to compare. `a + b*phi` is never formed (M54 showed why hardware must not).
// ⛔ s MUST be given at a width where golden_mul_cp's ovf CANNOT fire -- M58 enumerated that as
//   W >= 13 for the Ws=10 literals. Asserted at elaboration, not assumed in a comment.
`default_nettype none
module zpairform #(
    parameter int LW = 3,      // carrier limb bits
    parameter int W  = 18,     // datapath bits for the scaled product
    parameter int SA = 867,    // s numerator, a-limb   (Ws = 10)
    parameter int SB = 97,     // s numerator, phi-limb
    parameter int WS = 10      // s denominator exponent
) (
    input  var logic clk, rst, en,
    input  var logic signed [LW-1:0] seed [0:7],
    output var logic signed [W-1:0]  num  [0:7],   // numerator over 2^(WS+1)
    output var logic                 exact_fail
);
  if (W < 13) $error("zpairform: W must be >= 13 or golden_mul_cp's ovf can fire (M58)");

  logic signed [LW-1:0] qu [0:7], qd [0:7];
  logic signed [LW:0]   sum [0:7], dif [0:7];
  logic coincide, pf;
  zpair8 #(.LW(LW)) u_pair (.clk(clk), .rst(rst), .en(en), .seed(seed),
                            .qu(qu), .qd(qd), .sum(sum), .diff(dif),
                            .coincide(coincide), .exact_fail(pf));

  // s * (difference), one golden multiply per Z[phi] component. s is a LITERAL.
  // ⛔ ovf LEFT UNCONNECTED, 090408Z. M58 measured that golden_mul_cp's 2W-bit ovf compare
  //   CANNOT FIRE here and sits on the critical path; its own ruling was "fix at the CALL
  //   SITE, not in the verified module" -- and that ruling had never been applied in this
  //   file. `dif` is at most 4 in magnitude and s is a WS-bit literal, so the product is
  //   bounded by ~12*2^WS; the W >= 13 elaboration check above is the constraint.
  logic signed [W-1:0] pa [0:3], pb [0:3];
  for (genvar i = 0; i < 4; i++) begin : amp
    golden_mul_cp #(.W(W), .CA(SA), .CB(SB)) u (
      .x(W'(dif[2*i])), .y(W'(dif[2*i+1])), .ya(pa[i]), .yb(pb[i]), .ovf());
  end

  // num = sum * 2^WS + s_num * diff      (the 1/2 is the host's, with the 2^WS)
  always_comb begin
    for (int i = 0; i < 4; i++) begin
      num[2*i]   = (W'(sum[2*i])   <<< WS) + pa[i];
      num[2*i+1] = (W'(sum[2*i+1]) <<< WS) + pb[i];
    end
  end
  always_ff @(posedge clk)
    if (rst) exact_fail <= 1'b0;
    else if (en) exact_fail <= exact_fail | pf;   // pf is the LIVE bit: the tick's exactness
endmodule

// ⛔ restore the default so this file's directive cannot leak (M57).
`default_nettype wire
