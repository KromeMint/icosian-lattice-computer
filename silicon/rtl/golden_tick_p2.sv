// Deeper-pipelined tick: golden_qmul_p (2 internal stages) for both multiplies + a
// registered normalize. Stages: mul_L | add_L | mul_R | add_R | norm  => latency L=5.
// Value-identical to golden_tick, delayed by 5. ovf is carried and aligned to the output.
module golden_tick_p2 #(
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

    // left multiply g5*q  (latency 2, registered output t/st/ovf_a)
    wire signed [8*W-1:0] t;   wire signed [W-1:0] st;   wire ovf_a;
    golden_qmul_p #(.W(W)) u_left (.clk(clk), .p(g5n), .sp(P1), .q(q_in), .sq(s_in),
                                   .r(t), .sr(st), .ovf(ovf_a));
    // right multiply (g5*q)*g6  (latency 2, registered output q_raw/s_raw/ovf_b)
    wire signed [8*W-1:0] q_raw;  wire signed [W-1:0] s_raw;  wire ovf_b;
    golden_qmul_p #(.W(W)) u_right (.clk(clk), .p(t), .sp(st), .q(g6n), .sq(P1),
                                    .r(q_raw), .sr(s_raw), .ovf(ovf_b));
    // align ovf_a (valid with t, +2 early vs q_raw) forward by 2 cycles
    logic ova_d1, ova_d2;
    always_ff @(posedge clk) begin ova_d1 <= ovf_a; ova_d2 <= ova_d1; end

    // normalize (combinational) then register the output (stage 5)
    wire signed [8*W-1:0] qo_c;  wire signed [W-1:0] so_c;
    golden_norm_full #(.W(W), .K(8)) u_norm (.q_in(q_raw), .s_in(s_raw), .q_out(qo_c), .s_out(so_c));
    always_ff @(posedge clk) begin
        q_out <= qo_c; s_out <= so_c; ovf <= ova_d2 | ovf_b;
    end
endmodule
