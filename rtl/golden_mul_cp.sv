// Golden multiply by a COMPILE-TIME CONSTANT golden pair (CA,CB), passed as parameters.
// (CA + CB*phi) * (x + y*phi) = (CA*x + CB*y,  CA*y + CB*x + CB*y).
// With CA,CB literal params (0/±1 for unit-icosian components) every product folds at
// elaboration -> 0/±x/±y -> adds only, NO DSP.
module golden_mul_cp #(parameter int W=32, parameter int CA=0, parameter int CB=0)
  (input logic signed [W-1:0] x, input logic signed [W-1:0] y,
   output logic signed [W-1:0] ya, output logic signed [W-1:0] yb, output logic ovf);
  logic signed [2*W-1:0] pa, pb;
  assign pa = CA*x + CB*y;
  assign pb = CA*y + CB*x + CB*y;
  assign ya = pa[W-1:0]; assign yb = pb[W-1:0];
  assign ovf = (pa != {{W{ya[W-1]}},ya}) || (pb != {{W{yb[W-1]}},yb});
endmodule
