// One shared seam node: four golden pairs + one scale integer = 9 words.
// Pair map is golden_seam (conj, then ×φ²). Scale word PASSES THROUGH.
//
// ASSUMPTIONS, 140148Z, pending math/physics review:
//   - four quaternion components transform independently
//   - scale integer s is not mapped (spec describes "one value component")
//   - combinational reinterpret of one register, not a FIFO copy
// Pack, W-bit words, little-index first:
//   words 0..7 = (w_a,w_b, x_a,x_b, y_a,y_b, z_a,z_b)
//   word  8    = scale s
module golden_seam_node #(
    parameter int W = 16
) (
    input  logic signed [9*W-1:0] node_in,
    output logic signed [9*W-1:0] node_across,
    output logic signed [9*W-1:0] node_back,
    output logic                  ovf
);
    // SPEC-0039: W_seam = W_in+1. At W=16, a-b of two full-range
    // lanes does not fit. ovf is that truncation, not a surprise.
    logic [3:0] pair_ovf;
    genvar c;
    generate
        for (c = 0; c < 4; c = c + 1) begin : comp
            wire signed [W-1:0] a_w  = node_in[(2*c  )*W +: W];
            wire signed [W-1:0] b_w  = node_in[(2*c+1)*W +: W];
            wire signed [W-1:0] a_ac, b_ac, a_bk, b_bk;
            wire signed [W:0]   diff_w = {a_w[W-1], a_w} - {b_w[W-1], b_w};
            golden_seam #(.W(W)) u_pair (
                .a_in     (a_w),
                .b_in     (b_w),
                .a_across (a_ac),
                .b_across (b_ac),
                .a_back   (a_bk),
                .b_back   (b_bk)
            );
            assign node_across[(2*c  )*W +: W] = a_ac;
            assign node_across[(2*c+1)*W +: W] = b_ac;
            assign node_back  [(2*c  )*W +: W] = a_bk;
            assign node_back  [(2*c+1)*W +: W] = b_bk;
            assign pair_ovf[c] = (diff_w != {{1{b_ac[W-1]}}, b_ac});
        end
    endgenerate
    assign node_across[8*W +: W] = node_in[8*W +: W];
    assign node_back  [8*W +: W] = node_in[8*W +: W];
    assign ovf = |pair_ovf;
endmodule
