// golden_wmul.sv -- Z[phi] multiply by a COMPILE-TIME CONSTANT weight. The AI multiply.
//
// ⚑ THE POINT. golden_mul.sv needs four integer `*` and therefore DSPs because BOTH
//   operands are variables. In a quantized network the WEIGHT IS A CONSTANT, baked into
//   the bitstream. A constant multiply is shift-add. So the "0-DSP is derived not
//   achieved" gap may close simply by putting the weight in a parameter.
//   This file exists to MEASURE whether that is true, not to assert it.
//
// y = x * w  where x = a + b*phi (variable) and w = CA + CB*phi (constant)
//   (a + b phi)(c + d phi) = (ac + bd) + (ad + bc + bd) phi      [phi^2 = phi + 1]
// Oracle: the same identity in exact integer Z[phi] (verify_tick_pure.py's gmul).
//
// ⛔ NO DSP EXPECTED. If DSPs > 0 the claim is false and must be reported as false.
`default_nettype none
module golden_wmul #(parameter int W = 8, parameter int CA = 1, parameter int CB = 1) (
    input  var logic signed [W-1:0]   a,
    input  var logic signed [W-1:0]   b,
    output var logic signed [W-1:0]   ya,
    output var logic signed [W-1:0]   yb,
    output var logic                  ovf);
    // widen so the intermediate cannot wrap before we test it
    localparam int X = 2*W + 4;
    logic signed [X-1:0] aw, bw, t_a, t_b;
    assign aw = X'(a);
    assign bw = X'(b);
    assign t_a = aw*CA + bw*CB;                    // ac + bd
    assign t_b = aw*CB + bw*CA + bw*CB;            // ad + bc + bd
    assign ya = t_a[W-1:0];
    assign yb = t_b[W-1:0];
    assign ovf = (t_a != X'(signed'(ya))) || (t_b != X'(signed'(yb)));
endmodule

// A bank of lanes with DISTINCT constant weights, summed -- one golden dot product.
// Accumulation is golden_add, which is two integer adds. No multiplier anywhere.
module golden_dot #(parameter int W = 8, parameter int NL = 16) (
    input  var logic signed [NL*W-1:0] xa,
    input  var logic signed [NL*W-1:0] xb,
    output var logic signed [W-1:0]    ya,
    output var logic signed [W-1:0]    yb,
    output var logic                   ovf);
    // weights drawn from the CHEAP LATTICE: small |a|,|b|, cost = csd(|a|)+csd(|b|)+1 adds
    localparam int CAs [0:15] = '{ 1,-1, 2, 0, 1, 3,-2, 1, 0,-3, 2, 1,-1, 4, 0,-2};
    localparam int CBs [0:15] = '{ 1, 2,-1, 1, 3,-1, 2, 0,-2, 1, 1,-3, 4, 0, 2, 1};
    logic signed [W-1:0] pa [0:NL-1];
    logic signed [W-1:0] pb [0:NL-1];
    logic [NL-1:0] lane_ovf;
    genvar i;
    generate for (i = 0; i < NL; i++) begin : lane
        golden_wmul #(.W(W), .CA(CAs[i]), .CB(CBs[i])) u (
            .a(xa[i*W +: W]), .b(xb[i*W +: W]),
            .ya(pa[i]), .yb(pb[i]), .ovf(lane_ovf[i]));
    end endgenerate
    localparam int X = 2*W + 6;
    logic signed [X-1:0] sa, sb;
    always_comb begin
        sa = '0; sb = '0;
        for (int k = 0; k < NL; k++) begin
            sa += X'(pa[k]);
            sb += X'(pb[k]);
        end
    end
    assign ya = sa[W-1:0];
    assign yb = sb[W-1:0];
    assign ovf = (|lane_ovf) || (sa != X'(signed'(ya))) || (sb != X'(signed'(yb)));
endmodule
`default_nettype wire
