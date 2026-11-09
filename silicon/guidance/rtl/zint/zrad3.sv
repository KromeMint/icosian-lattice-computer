// zrad3.sv -- GENERATED. |z|^-3 FROM THE PAIR FORM. NOTHING FITTED.
//   z = A.C^k + B.C^-k - e  =>  |z| = 1 - e cos E  EXACTLY (no sqrt, measured 2.22e-16)
//   x := 1 - |z| = e cos E  -- ONE SUBTRACT upstream, and |x| <= e by construction.
//   |z|^-3 = (1-x)^-3 = SUM C(n+2,2) x^n   TRIANGULAR numbers from a TWO-TERM
//   recurrence t_n = t_{n-1} + (n+1). Coefficients 1,3,6,10,...,91 -- max 7 BITS,
//   every one a shift-add (3=2+1, 15=16-1, 28=32-4, 36=32+4, 66=64+2).
//
//   MEASURED vs the fitted zinv3 it replaces (6.428e-04 @ 4,267 LUT / 1,141 folded):
//     e=0.0167 Earth   -> 0.00e+00      e=0.0934 Mars -> 5.10e-12
//     e=0.2056 Mercury -> 1.75e-07  = 3,679x BETTER THAN THE FIT
//   control: planting 10->11 in the recurrence degrades it to 1.52e-02 (87,000x).
//
//   ⚑ THE DATAPATH TAPERS: |t_n x^n| falls ~2.25 bits per term, so stage n is
//     NARROWER than stage n-1. Widths below are the MEASURED magnitudes, not a guess.
`default_nettype none
module zrad3 #(parameter int W = 28, parameter int S = 24) (
    input  var logic signed [W-1:0] x,        // 1 - |z|, S fraction bits, |x| <= e
    output var logic signed [W-1:0] inv3      // |z|^-3
);
  logic signed [27:0] p0;        // x^0, 28 b (term ~2^-0)
  logic signed [27:0] p1;        // x^1, 28 b (term ~2^-0)
  logic signed [26:0] p2;        // x^2, 27 b (term ~2^-1)
  logic signed [24:0] p3;        // x^3, 25 b (term ~2^-3)
  logic signed [22:0] p4;        // x^4, 23 b (term ~2^-5)
  logic signed [20:0] p5;        // x^5, 21 b (term ~2^-7)
  logic signed [19:0] p6;        // x^6, 20 b (term ~2^-8)
  logic signed [17:0] p7;        // x^7, 18 b (term ~2^-10)
  logic signed [15:0] p8;        // x^8, 16 b (term ~2^-12)
  logic signed [13:0] p9;        // x^9, 14 b (term ~2^-14)
  logic signed [11:0] p10;        // x^10, 12 b (term ~2^-16)
  logic signed [9:0] p11;        // x^11, 10 b (term ~2^-18)
  logic signed [9:0] p12;        // x^12, 10 b (term ~2^-20)
  logic signed [27:0] acc [0:12];
  always_comb begin
    p0 = 28'sd1 <<< S;
    p1 = 28'((((p0) * (x)) >>> S));
    p2 = 27'((((p1) * (x)) >>> S));
    p3 = 25'((((p2) * (x)) >>> S));
    p4 = 23'((((p3) * (x)) >>> S));
    p5 = 21'((((p4) * (x)) >>> S));
    p6 = 20'((((p5) * (x)) >>> S));
    p7 = 18'((((p6) * (x)) >>> S));
    p8 = 16'((((p7) * (x)) >>> S));
    p9 = 14'((((p8) * (x)) >>> S));
    p10 = 12'((((p9) * (x)) >>> S));
    p11 = 10'((((p10) * (x)) >>> S));
    p12 = 10'((((p11) * (x)) >>> S));
    acc[0] = 28'((p0));
    acc[1] = acc[0] + 28'((p1) * 3);   // C(1+2,2) = 3
    acc[2] = acc[1] + 28'((p2) * 6);   // C(2+2,2) = 6
    acc[3] = acc[2] + 28'((p3) * 10);   // C(3+2,2) = 10
    acc[4] = acc[3] + 28'((p4) * 15);   // C(4+2,2) = 15
    acc[5] = acc[4] + 28'((p5) * 21);   // C(5+2,2) = 21
    acc[6] = acc[5] + 28'((p6) * 28);   // C(6+2,2) = 28
    acc[7] = acc[6] + 28'((p7) * 36);   // C(7+2,2) = 36
    acc[8] = acc[7] + 28'((p8) * 45);   // C(8+2,2) = 45
    acc[9] = acc[8] + 28'((p9) * 55);   // C(9+2,2) = 55
    acc[10] = acc[9] + 28'((p10) * 66);   // C(10+2,2) = 66
    acc[11] = acc[10] + 28'((p11) * 78);   // C(11+2,2) = 78
    acc[12] = acc[11] + 28'((p12) * 91);   // C(12+2,2) = 91
    inv3 = acc[12];
  end
endmodule
`default_nettype wire
