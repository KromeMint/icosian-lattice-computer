// Tick pipelined at the REAL bottleneck: the normalize. NOTE golden_norm_full ignores its
// K param (always 8 stages), so we chain golden_norm by hand: 4 stages | register | 4 stages.
// Stages: mul_L | add_L | mul_R | add_R | norm[0:3] | norm[4:7]  => latency L=6.
// Value-identical to golden_tick, delayed by 6 (8 normalize steps total, same as K=8).
module golden_tick_p3 #(
    parameter int W = 16
) (
    input  logic                  clk,
    input  logic signed [8*W-1:0] q_in,
    input  logic signed [W-1:0]   s_in,
    output logic signed [8*W-1:0] q_out,
    output logic signed [W-1:0]   s_out,
    output logic                  ovf
);
    localparam signed [W-1:0] Z0='0, P1=1, M1=-1;
    wire signed [8*W-1:0] g5n, g6n;
    assign g5n[0*W+:W]=Z0; assign g5n[1*W+:W]=M1; assign g5n[2*W+:W]=M1; assign g5n[3*W+:W]=Z0;
    assign g5n[4*W+:W]=P1; assign g5n[5*W+:W]=M1; assign g5n[6*W+:W]=Z0; assign g5n[7*W+:W]=Z0;
    assign g6n[0*W+:W]=P1; assign g6n[1*W+:W]=Z0; assign g6n[2*W+:W]=Z0; assign g6n[3*W+:W]=M1;
    assign g6n[4*W+:W]=Z0; assign g6n[5*W+:W]=Z0; assign g6n[6*W+:W]=P1; assign g6n[7*W+:W]=M1;

    // left/right multiplies (each latency 2, registered output)
    wire signed [8*W-1:0] t;      wire signed [W-1:0] st;      wire ovf_a;
    golden_qmul_p #(.W(W)) u_left  (.clk(clk), .p(g5n), .sp(P1), .q(q_in), .sq(s_in),
                                    .r(t), .sr(st), .ovf(ovf_a));
    wire signed [8*W-1:0] q_raw;  wire signed [W-1:0] s_raw;  wire ovf_b;
    golden_qmul_p #(.W(W)) u_right (.clk(clk), .p(t), .sp(st), .q(g6n), .sq(P1),
                                    .r(q_raw), .sr(s_raw), .ovf(ovf_b));

    // normalize stage 1: 4 chained golden_norm  (q_raw -> a4)
    wire signed [8*W-1:0] a1,a2,a3,a4;  wire signed [W-1:0] sa1,sa2,sa3,sa4;
    golden_norm #(.W(W)) u_n0(.q_in(q_raw),.s_in(s_raw),.q_out(a1),.s_out(sa1),.did());
    golden_norm #(.W(W)) u_n1(.q_in(a1),  .s_in(sa1),  .q_out(a2),.s_out(sa2),.did());
    golden_norm #(.W(W)) u_n2(.q_in(a2),  .s_in(sa2),  .q_out(a3),.s_out(sa3),.did());
    golden_norm #(.W(W)) u_n3(.q_in(a3),  .s_in(sa3),  .q_out(a4),.s_out(sa4),.did());
    logic signed [8*W-1:0] nq1_r;  logic signed [W-1:0] ns1_r;

    // normalize stage 2: 4 chained golden_norm  (nq1_r -> b4)
    wire signed [8*W-1:0] b1,b2,b3,b4;  wire signed [W-1:0] sb1,sb2,sb3,sb4;
    golden_norm #(.W(W)) u_n4(.q_in(nq1_r),.s_in(ns1_r),.q_out(b1),.s_out(sb1),.did());
    golden_norm #(.W(W)) u_n5(.q_in(b1),   .s_in(sb1),  .q_out(b2),.s_out(sb2),.did());
    golden_norm #(.W(W)) u_n6(.q_in(b2),   .s_in(sb2),  .q_out(b3),.s_out(sb3),.did());
    golden_norm #(.W(W)) u_n7(.q_in(b3),   .s_in(sb3),  .q_out(b4),.s_out(sb4),.did());

    // ovf alignment: ovf_a valid with t (2 early vs q_raw); carry both to the output
    logic ova_d1, ova_d2, ovf_n1;
    always_ff @(posedge clk) begin
        ova_d1 <= ovf_a;  ova_d2 <= ova_d1;      // align ovf_a to q_raw
        ovf_n1 <= ova_d2 | ovf_b;                // registered at the norm1 boundary
        nq1_r  <= a4;     ns1_r <= sa4;          // norm1 register (after 4 stages)
        q_out  <= b4;     s_out <= sb4;  ovf <= ovf_n1;   // norm2 register (output)
    end
endmodule
