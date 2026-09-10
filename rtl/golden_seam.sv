// Exact Z[phi] seam for one golden coefficient pair.
// Across: conjugate (a,b)->(a+b,-b), then scale by phi^2=(1,1).
// Inverse: scale by phi^-2=(2,-1), then conjugate.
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
