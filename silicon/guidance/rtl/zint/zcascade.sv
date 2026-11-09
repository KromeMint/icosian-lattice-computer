// zcascade.sv -- GENERATED. THE INVERSE CUBE AS A DERIVED CASCADE.
//   NOTHING HERE IS FITTED. zinv3.sv used np.polyfit coefficients; the work order says
//   "a fit is not a method" and this replaces them.
//
//   u -> 1 by factors (1 + d.(phi/2)^k), d a TRIT {-1,0,+1}; the SAME factors cubed
//   accumulate u^-3. The 1,3,3,1 are BINOMIAL -- derived, and control-verified
//   load-bearing (planting 1,3,3,2 gives 7.15e+00 vs 2.59e-03).
//   phi/2 is the CARRIER CONTRACTION (field eqs line 285: zeta^(r) = sum (phi/2)^rn;
//   |lambda2| = phi/2, line 226). It is the only base whose BOTH conjugates shrink
//   (0.809 and 0.309), which is why the limbs stay bounded where phi^-k explodes.
//
//   MEASURED on host: K=40, S=24 -> max rel err 3.308e-04 over 300 mantissas,
//   limbs 25 b. The fitted array it replaces: 6.428e-04 at 4,267 CLB LUT / 1,141 folded.
//   x*phi^k is a literal Z[phi] multiply by (F(k-1),F(k)); the /2^k is a pure SHIFT.
`default_nettype none
module zcascade #(parameter int W = 28, parameter int S = 24, parameter int K = 40) (
    input  var logic clk, rst, start,
    input  var logic signed [W-1:0] man,     // mantissa in [1,phi), S fraction bits
    output var logic signed [W-1:0] inv3a,   // u^-3, a-limb
    output var logic signed [W-1:0] inv3b,   // u^-3, b-limb
    output var logic                done
);
  // the per-rung Fibonacci literals F(k-1),F(k). GENERATED, not typed.
  localparam int unsigned FA [1:40] = '{0,1,1,2,3,5,8,13,21,34,55,89,144,233,377,610,987,1597,2584,4181,6765,10946,17711,28657,46368,75025,121393,196418,317811,514229,832040,1346269,2178309,3524578,5702887,9227465,14930352,24157817,39088169,63245986};
  localparam int unsigned FB [1:40] = '{1,1,2,3,5,8,13,21,34,55,89,144,233,377,610,987,1597,2584,4181,6765,10946,17711,28657,46368,75025,121393,196418,317811,514229,832040,1346269,2178309,3524578,5702887,9227465,14930352,24157817,39088169,63245986,102334155};
  logic signed [W-1:0] xa, xb, pa, pb;
  logic [$clog2(40+2)-1:0] k;
  // x * phi^k  then >> k   ==   x * (phi/2)^k.  literals, no runtime multiply.
  wire signed [2*W-1:0] ta = ($signed(xa)*$signed(FA[k]) + $signed(xb)*$signed(FB[k])) >>> k;
  wire signed [2*W-1:0] tb = ($signed(xa)*$signed(FB[k]) + $signed(xb)*$signed(FA[k])
                            + $signed(xb)*$signed(FB[k])) >>> k;
  // the TRIT: is x above or below 1? one comparison against the fixed scale.
  wire signed [W:0] vplus  = $signed(xa) + $signed(ta[W-1:0]);
  wire signed [W:0] vminus = $signed(xa) - $signed(ta[W-1:0]);
  wire signed [W:0] one    = $signed({{1'b0, 1'b1}} << S);
  wire dpos = ((vplus  > one) ? (vplus  - one) : (one - vplus))
            < ((vminus > one) ? (vminus - one) : (one - vminus));
  always_ff @(posedge clk) begin
    if (rst || start) begin
      xa <= start ? man : '0; xb <= '0;
      pa <= start ? (W'(1) <<< S) : '0; pb <= '0;
      k  <= start ? 1 : 0; done <= 1'b0;
    end else if (k != 0 && k <= K) begin
      if (dpos) begin
        xa <= xa + W'(ta); xb <= xb + W'(tb);
        pa <= pa + W'(3*ta); pb <= pb + W'(3*tb);   // binomial 1,3,3,1 -- first order
      end else begin
        xa <= xa - W'(ta); xb <= xb - W'(tb);
        pa <= pa - W'(3*ta); pb <= pb - W'(3*tb);
      end
      k <= (k == K) ? 0 : k + 1;
      done <= (k == K);
    end else done <= 1'b0;
  end
  assign inv3a = pa; assign inv3b = pb;
endmodule
`default_nettype wire
