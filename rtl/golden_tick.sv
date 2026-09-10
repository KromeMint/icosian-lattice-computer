// Arithmetic tick C(q) = g5 q g6.
// g5, g6 are the SAME pair Lattice_geometry_generator.py uses for the
// permutation (find_order 5 / 6), as Z[phi] numerators over 2:
//   g5 = ((0,-1), (-1,0), (1,-1), (0,0)) / 2
//   g6 = ((1, 0), (0,-1), (0, 0), (1,-1)) / 2
// Not the ALU-note Hurwitz (1,-1,-1,-1)/2. That walk is a qmul check only.
module golden_tick #(
    parameter int W = 32
) (
    input  logic signed [8*W-1:0] q_in,
    input  logic signed [W-1:0]   s_in,
    output logic signed [8*W-1:0] q_out,
    output logic signed [W-1:0]   s_out,
    output logic                  ovf
);
    localparam signed [W-1:0] Z0 = '0;
    localparam signed [W-1:0] P1 = 1;
    localparam signed [W-1:0] M1 = -1;

    wire signed [8*W-1:0] g5n;
    wire signed [8*W-1:0] g6n;
    assign g5n[0*W+:W] = Z0;  // w_a = 0
    assign g5n[1*W+:W] = M1;  // w_b = -1
    assign g5n[2*W+:W] = M1;  // x_a = -1
    assign g5n[3*W+:W] = Z0;  // x_b = 0
    assign g5n[4*W+:W] = P1;  // y_a = 1
    assign g5n[5*W+:W] = M1;  // y_b = -1
    assign g5n[6*W+:W] = Z0;  // z_a = 0
    assign g5n[7*W+:W] = Z0;  // z_b = 0

    assign g6n[0*W+:W] = P1;  // w_a = 1
    assign g6n[1*W+:W] = Z0;  // w_b = 0
    assign g6n[2*W+:W] = Z0;  // x_a = 0
    assign g6n[3*W+:W] = M1;  // x_b = -1
    assign g6n[4*W+:W] = Z0;  // y_a = 0
    assign g6n[5*W+:W] = Z0;  // y_b = 0
    assign g6n[6*W+:W] = P1;  // z_a = 1
    assign g6n[7*W+:W] = M1;  // z_b = -1

    wire signed [8*W-1:0] t, q_raw;
    wire signed [W-1:0]   st, s_raw;
    wire ovf_a, ovf_b;

    golden_qmul #(.W(W)) u_left (
        .p(g5n), .sp(P1), .q(q_in), .sq(s_in),
        .r(t), .sr(st), .ovf(ovf_a)
    );
    golden_qmul #(.W(W)) u_right (
        .p(t), .sp(st), .q(g6n), .sq(P1),
        .r(q_raw), .sr(s_raw), .ovf(ovf_b)
    );
    // REVIEW-0061: C then normalize. Value unchanged; s drops by the 2s pulled out.
    golden_norm_full #(.W(W), .K(8)) u_norm (
        .q_in(q_raw), .s_in(s_raw),
        .q_out(q_out), .s_out(s_out)
    );
    assign ovf = ovf_a | ovf_b;
endmodule
