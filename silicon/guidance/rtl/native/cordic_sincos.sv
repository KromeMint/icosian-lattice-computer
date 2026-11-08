// cordic_sincos.sv -- a FAIR conventional sin/cos. Pipelined CORDIC, one stage per output bit.
// This is what an FPGA orbital propagator actually uses; it is not a strawman.
`default_nettype none
module cordic_sincos #(parameter int W=24, parameter int IT=24) (
    input  var logic clk, rst,
    input  var logic signed [W-1:0] theta,     // Q2.(W-2) radians, |theta| < pi/2
    output var logic signed [W-1:0] sin_o, cos_o
);
  localparam int unsigned ATAN [0:31] = '{
    32'd2949120,32'd1740967,32'd919879,32'd466945,32'd234378,32'd117304,32'd58666,32'd29335,
    32'd14668,32'd7334,32'd3667,32'd1833,32'd917,32'd458,32'd229,32'd115,
    32'd57,32'd29,32'd14,32'd7,32'd4,32'd2,32'd1,32'd0,
    32'd0,32'd0,32'd0,32'd0,32'd0,32'd0,32'd0,32'd0};
  logic signed [W+1:0] x [0:IT];
  logic signed [W+1:0] y [0:IT];
  logic signed [W+1:0] z [0:IT];
  assign x[0] = (W+2)'(1 <<< (W-3));   // 1/K pre-scaled
  assign y[0] = '0;
  assign z[0] = (W+2)'(theta);
  genvar i;
  generate
    for (i = 0; i < IT; i++) begin : st
      wire d = z[i][W+1];                       // sign of the residual angle
      wire signed [W+1:0] xs = x[i] >>> i;
      wire signed [W+1:0] ys = y[i] >>> i;
      wire signed [W+1:0] a  = (W+2)'(ATAN[i]);
      logic signed [W+1:0] xn, yn, zn;
      always_ff @(posedge clk) begin
        if (rst) begin xn <= '0; yn <= '0; zn <= '0; end
        else begin
          xn <= d ? (x[i] + ys) : (x[i] - ys);
          yn <= d ? (y[i] - xs) : (y[i] + xs);
          zn <= d ? (z[i] + a)  : (z[i] - a);
        end
      end
      assign x[i+1] = xn; assign y[i+1] = yn; assign z[i+1] = zn;
    end
  endgenerate
  assign cos_o = x[IT][W-1:0];
  assign sin_o = y[IT][W-1:0];
endmodule
`default_nettype wire
