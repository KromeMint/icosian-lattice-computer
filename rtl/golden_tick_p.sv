// Pipelined arithmetic tick C(q) = g5 q g6, then normalize. Same math as golden_tick,
// but 3 registered stages to break the long combinational path (raise fmax):
//   stage 1 = qmul_left (g5*q) | stage 2 = qmul_right (*g6) | stage 3 = normalize.
// Latency L = 3 cycles, feed-forward (no back-pressure). ovf is OR-accumulated down the pipe.
// g5,g6 identical to golden_tick.sv (Z[phi] numerators over 2). Value-equivalent to
// golden_tick with a 3-cycle delay.
module golden_tick_p #(
    parameter int W = 16
) (
    input  logic                  clk,
    input  logic signed [8*W-1:0] q_in,
    input  logic signed [W-1:0]   s_in,
    output logic signed [8*W-1:0] q_out,
    output logic signed [W-1:0]   s_out,
    output logic                  ovf
);
    localparam signed [W-1:0] Z0 = '0;
    localparam signed [W-1:0] P1 = 1;
    localparam signed [W-1:0] M1 = -1;

    wire signed [8*W-1:0] g5n, g6n;
    assign g5n[0*W+:W]=Z0; assign g5n[1*W+:W]=M1; assign g5n[2*W+:W]=M1; assign g5n[3*W+:W]=Z0;
    assign g5n[4*W+:W]=P1; assign g5n[5*W+:W]=M1; assign g5n[6*W+:W]=Z0; assign g5n[7*W+:W]=Z0;
    assign g6n[0*W+:W]=P1; assign g6n[1*W+:W]=Z0; assign g6n[2*W+:W]=Z0; assign g6n[3*W+:W]=M1;
    assign g6n[4*W+:W]=Z0; assign g6n[5*W+:W]=Z0; assign g6n[6*W+:W]=P1; assign g6n[7*W+:W]=M1;

    // ---- stage 1: left multiply g5 * q_in ----
    wire signed [8*W-1:0] t_c;   wire signed [W-1:0] st_c;   wire ovf_a_c;
    golden_qmul #(.W(W)) u_left (
        .p(g5n), .sp(P1), .q(q_in), .sq(s_in), .r(t_c), .sr(st_c), .ovf(ovf_a_c));
    logic signed [8*W-1:0] t_r;  logic signed [W-1:0] st_r;  logic ovf1_r;
    always_ff @(posedge clk) begin t_r <= t_c; st_r <= st_c; ovf1_r <= ovf_a_c; end

    // ---- stage 2: right multiply (g5*q) * g6 ----
    wire signed [8*W-1:0] qr_c;  wire signed [W-1:0] sr_c;   wire ovf_b_c;
    golden_qmul #(.W(W)) u_right (
        .p(t_r), .sp(st_r), .q(g6n), .sq(P1), .r(qr_c), .sr(sr_c), .ovf(ovf_b_c));
    logic signed [8*W-1:0] qr_r;  logic signed [W-1:0] sr_r;  logic ovf2_r;
    always_ff @(posedge clk) begin qr_r <= qr_c; sr_r <= sr_c; ovf2_r <= ovf1_r | ovf_b_c; end

    // ---- stage 3: normalize ----
    wire signed [8*W-1:0] qo_c;  wire signed [W-1:0] so_c;
    golden_norm_full #(.W(W), .K(8)) u_norm (
        .q_in(qr_r), .s_in(sr_r), .q_out(qo_c), .s_out(so_c));
    always_ff @(posedge clk) begin q_out <= qo_c; s_out <= so_c; ovf <= ovf2_r; end
endmodule
