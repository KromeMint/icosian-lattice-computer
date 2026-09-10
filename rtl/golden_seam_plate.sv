// The spec seam: twelve shared nodes × nine integers = 108 integers.
// Golden_Seam_and_Pipeline.docx; Lattice_Full_Architecture cell-centers 107–118.
//
// Node n in this vector is architecture index (107 + n).
// This is a combinational transform on one 108-word register file —
// "there is no send" — pending physics-review on that reading.
// Pair primitive unchanged. W default 16 matches golden_seam / 289-grid TB.
module golden_seam_plate #(
    parameter int W = 16,
    parameter int N = 12
) (
    input  logic signed [N*9*W-1:0] state_in,
    output logic signed [N*9*W-1:0] state_across,
    output logic signed [N*9*W-1:0] state_back,
    output logic                    ovf
);
    logic [N-1:0] node_ovf;
    genvar n;
    generate
        for (n = 0; n < N; n = n + 1) begin : nd
            golden_seam_node #(.W(W)) u_node (
                .node_in     (state_in    [n*9*W +: 9*W]),
                .node_across (state_across[n*9*W +: 9*W]),
                .node_back   (state_back  [n*9*W +: 9*W]),
                .ovf         (node_ovf[n])
            );
        end
    endgenerate
    assign ovf = |node_ovf;
endmodule
