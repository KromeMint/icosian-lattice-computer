`default_nettype none
module pair36 #(parameter int W=24) (input var logic clk, rst, en,
                                     output var logic signed [36*W-1:0] px, py);
  genvar g;
  generate for (g=0; g<36; g++) begin : p
    pair_prop #(.W(W)) u (.clk(clk), .rst(rst), .en(en),
                          .px(px[g*W +: W]), .py(py[g*W +: W]));
  end endgenerate
endmodule
module kepler36 #(parameter int W=24, parameter int NEWT=3) (
    input var logic clk, rst,
    input var logic signed [36*W-1:0] M, ecc, semi,
    output var logic signed [36*W-1:0] px, py);
  genvar g;
  generate for (g=0; g<36; g++) begin : k
    kepler_prop #(.W(W), .NEWT(NEWT)) u (.clk(clk), .rst(rst),
      .M(M[g*W +: W]), .ecc(ecc[g*W +: W]), .semi(semi[g*W +: W]),
      .px(px[g*W +: W]), .py(py[g*W +: W]));
  end endgenerate
endmodule
`default_nettype wire
