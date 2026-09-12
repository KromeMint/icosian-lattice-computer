// Const-folded arithmetic tick: g5 * q_in * g6, then normalize. 0 DSP (g5,g6 folded as params).
// Bit-exact drop-in for golden_tick. Scale: two unit multiplies add 2 to the scale (as golden_tick).
module golden_tick_const #(parameter int W=32)
  (input logic signed [8*W-1:0] q_in, input logic signed [W-1:0] s_in,
   output logic signed [8*W-1:0] q_out, output logic signed [W-1:0] s_out, output logic ovf);
  wire signed [8*W-1:0] t, q_raw; wire ovf_a, ovf_b;
  golden_qmul_lc #(W) u_left  (.q(q_in), .r(t),     .ovf(ovf_a));  // g5 * q_in
  golden_qmul_rc #(W) u_right (.p(t),    .r(q_raw), .ovf(ovf_b));  // t  * g6
  golden_norm_full #(.W(W), .K(8)) u_norm (.q_in(q_raw), .s_in(s_in + W'(2)), .q_out(q_out), .s_out(s_out));
  assign ovf = ovf_a | ovf_b;
endmodule
