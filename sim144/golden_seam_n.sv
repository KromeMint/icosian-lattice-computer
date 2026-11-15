`default_nettype none
module golden_seam_n #(parameter int W = 8, parameter int NPAIR = 4) (
    // ⛔ `var` is REQUIRED: this module sits under `default_nettype none`. Verilator
    //   --lint-only accepted it; Vivado rejected it. Verilator lint is NOT a Vivado gate.
    input  var logic signed [(2*NPAIR+1)*W-1:0] node_in,
    output var logic signed [(2*NPAIR+1)*W-1:0] node_across,
    output var logic                            ovf);
  logic [NPAIR-1:0] po;
  genvar c;
  generate for (c = 0; c < NPAIR; c++) begin : pr
    wire signed [W-1:0] a = node_in[(2*c  )*W +: W];
    wire signed [W-1:0] b = node_in[(2*c+1)*W +: W];
    wire signed [W:0]   d = {a[W-1], a} - {b[W-1], b};
    assign node_across[(2*c  )*W +: W] = a;
    assign node_across[(2*c+1)*W +: W] = d[W-1:0];
    assign po[c] = (d != {{1{d[W-1]}}, d[W-1:0]});
  end endgenerate
  assign node_across[2*NPAIR*W +: W] = node_in[2*NPAIR*W +: W];   // scale passes through
  assign ovf = |po;
endmodule
`default_nettype wire
