// 120-node 9-int file. Seam is a combinational VIEW of nodes 107–118
// (PHYS-0040: one file, two views, no FIFO, no copy).
// Pack per node: words 0..7 golden pairs, word 8 = s. Matches golden_seam_node.
module golden_carrier #(
    parameter int W = 32
) (
    input  logic signed [120*9*W-1:0] state,
    output logic signed [12*9*W-1:0]  seam_raw,
    output logic signed [12*9*W-1:0]  seam_across,
    output logic signed [12*9*W-1:0]  seam_back,
    output logic                      seam_ovf
);
    genvar n;
    generate
        for (n = 0; n < 12; n = n + 1) begin : sv
            localparam int SRC = 107 + n;
            assign seam_raw[n*9*W +: 9*W] = state[SRC*9*W +: 9*W];
        end
    endgenerate
    golden_seam_plate #(.W(W), .N(12)) u_view (
        .state_in    (seam_raw),
        .state_across(seam_across),
        .state_back  (seam_back),
        .ovf         (seam_ovf)
    );
endmodule
