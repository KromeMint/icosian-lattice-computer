// Up to K one-step normalizes in one combo path. Icosian ticks need 1–2.
module golden_norm_full #(
    parameter int W = 32,
    parameter int K = 8
) (
    input  logic signed [8*W-1:0] q_in,
    input  logic signed [W-1:0]   s_in,
    output logic signed [8*W-1:0] q_out,
    output logic signed [W-1:0]   s_out
);
    wire signed [8*W-1:0] q0, q1, q2, q3, q4, q5, q6, q7, q8;
    wire signed [W-1:0]   s0, s1, s2, s3, s4, s5, s6, s7, s8;
    assign q0 = q_in;
    assign s0 = s_in;
    golden_norm #(.W(W)) u0(.q_in(q0),.s_in(s0),.q_out(q1),.s_out(s1),.did());
    golden_norm #(.W(W)) u1(.q_in(q1),.s_in(s1),.q_out(q2),.s_out(s2),.did());
    golden_norm #(.W(W)) u2(.q_in(q2),.s_in(s2),.q_out(q3),.s_out(s3),.did());
    golden_norm #(.W(W)) u3(.q_in(q3),.s_in(s3),.q_out(q4),.s_out(s4),.did());
    golden_norm #(.W(W)) u4(.q_in(q4),.s_in(s4),.q_out(q5),.s_out(s5),.did());
    golden_norm #(.W(W)) u5(.q_in(q5),.s_in(s5),.q_out(q6),.s_out(s6),.did());
    golden_norm #(.W(W)) u6(.q_in(q6),.s_in(s6),.q_out(q7),.s_out(s7),.did());
    golden_norm #(.W(W)) u7(.q_in(q7),.s_in(s7),.q_out(q8),.s_out(s8),.did());
    assign q_out = q8;
    assign s_out = s8;
endmodule
