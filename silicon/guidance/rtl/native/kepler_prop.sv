// kepler_prop.sv -- THE CONVENTIONAL FPGA ORBITAL PROPAGATOR, built fairly.
// Given mean anomaly M, solve Kepler by Newton, form the true anomaly, build the position.
//   E_{n+1} = E_n - (E_n - e sin E_n - M)/(1 - e cos E_n)
// Each Newton step needs a sin, a cos, a multiply and a DIVIDE. NEWT steps are unrolled so the
// comparison is latency-for-latency against a pipelined native engine.
`default_nettype none
module kepler_prop #(parameter int W=24, parameter int NEWT=3, parameter int IT=24) (
    input  var logic clk, rst,
    input  var logic signed [W-1:0] M,         // mean anomaly
    input  var logic signed [W-1:0] ecc,       // eccentricity
    input  var logic signed [W-1:0] semi,      // semi-major axis
    output var logic signed [W-1:0] px, py     // in-plane position
);
  logic signed [W-1:0] E   [0:NEWT];
  logic signed [W-1:0] sE  [0:NEWT-1];
  logic signed [W-1:0] cE  [0:NEWT-1];
  assign E[0] = M;                              // standard seed
  genvar n;
  generate
    for (n = 0; n < NEWT; n++) begin : newton
      cordic_sincos #(.W(W), .IT(IT)) u_sc (.clk(clk), .rst(rst), .theta(E[n]),
                                            .sin_o(sE[n]), .cos_o(cE[n]));
      // f  = E - e sinE - M          : 1 multiply
      // f' = 1 - e cosE              : 1 multiply
      // E' = E - f/f'                : 1 DIVIDE  <- the expensive one
      wire signed [2*W-1:0] es = $signed(ecc) * $signed(sE[n]);
      wire signed [2*W-1:0] ec = $signed(ecc) * $signed(cE[n]);
      wire signed [W-1:0]   f  = E[n] - W'(es >>> (W-2)) - M;
      wire signed [W-1:0]   fp = W'(1 <<< (W-2)) - W'(ec >>> (W-2));
      logic signed [W-1:0] q;
      always_ff @(posedge clk) begin
        if (rst) q <= '0;
        else     q <= (fp == '0) ? '0 : W'(($signed({f, {(W-2){1'b0}}})) / $signed(fp));
      end
      assign E[n+1] = E[n] - q;
    end
  endgenerate
  // position from the converged E: x = a(cos E - e), y = a sqrt(1-e^2) sin E
  logic signed [W-1:0] sF, cF;
  cordic_sincos #(.W(W), .IT(IT)) u_fin (.clk(clk), .rst(rst), .theta(E[NEWT]),
                                         .sin_o(sF), .cos_o(cF));
  // sqrt(1-e^2) by one Newton step on the reciprocal-sqrt seed -- still a multiply chain
  wire signed [2*W-1:0] e2  = $signed(ecc) * $signed(ecc);
  wire signed [W-1:0]   om  = W'(1 <<< (W-2)) - W'(e2 >>> (W-2));
  wire signed [2*W-1:0] sq  = $signed(om) * $signed(om);
  wire signed [W-1:0]   rt  = W'((W'(1 <<< (W-2)) + om) >>> 1);
  wire signed [2*W-1:0] xx  = $signed(semi) * $signed(cF - ecc);
  wire signed [2*W-1:0] yy  = $signed(semi) * $signed(W'(($signed(rt)*$signed(sF)) >>> (W-2)));
  always_ff @(posedge clk) begin
    if (rst) begin px <= '0; py <= '0; end
    else begin px <= W'(xx >>> (W-2)); py <= W'(yy >>> (W-2)); end
  end
endmodule
`default_nettype wire
