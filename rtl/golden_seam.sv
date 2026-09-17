// Z[phi] seam for one golden coefficient pair.
// Across: conjugate (a,b)->(a+b,-b), then scale by phi^2=(1,1).
// Inverse: scale by phi^-2=(2,-1), then conjugate.
// EXACTNESS BOUND (SPEC-0039): across b = a-b needs W+1 bits; at output width W it truncates for
// |a-b| > 2^(W-1) (e.g. W=16, a=32000,b=-32000 -> b_across=-1536, exact 64000). This is DETECTED, not
// silent: golden_seam_node raises `ovf` on exactly that case. The across/back round-trip is mod-2^W
// self-consistent (recovers the input). For fully-exact across values, drive with W+1 headroom.
module golden_seam #(parameter int W = 16) (
    input  logic signed [W-1:0] a_in,
    input  logic signed [W-1:0] b_in,
    output logic signed [W-1:0] a_across,
    output logic signed [W-1:0] b_across,
    output logic signed [W-1:0] a_back,
    output logic signed [W-1:0] b_back
);
    logic signed [W:0] ca, cb;
    logic signed [W+1:0] sa, sb;
    logic signed [W+1:0] ia, ib;
    logic signed [W+1:0] ba, bb;

    assign ca = a_in + b_in;
    assign cb = -b_in;
    assign sa = ca + cb;
    assign sb = ca + (cb <<< 1);
    assign a_across = sa[W-1:0];
    assign b_across = sb[W-1:0];

    assign ia = (a_across <<< 1) - b_across;
    assign ib = -a_across + b_across;
    assign ba = ia + ib;
    assign bb = -ib;
    assign a_back = ba[W-1:0];
    assign b_back = bb[W-1:0];
endmodule
