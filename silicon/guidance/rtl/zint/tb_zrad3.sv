`timescale 1ns/1ps
module tb_zrad3;
  localparam int W=28, S=24;
  `include "zrad3_vectors.vh"
  logic signed [W-1:0] x, y_good, y_bad;
  zrad3     #(.W(W),.S(S)) dut (.x(x), .inv3(y_good));
  zrad3_bad #(.W(W),.S(S)) bad (.x(x), .inv3(y_bad));
  int n=0, mism=0, caught=0;
  initial begin
    for (int i=0; i<NVEC; i++) begin
      x = VX[i]; #1; n++;
      if (y_good !== VY[i]) begin
        mism++;
        if (mism<4) $display("MISMATCH i=%0d x=%0d got=%0d exp=%0d", i, VX[i], y_good, VY[i]);
      end
      if (y_bad !== VY[i]) caught++;   // the planted build MUST differ
    end
    $display("ZRAD3_VS_HOST n=%0d mismatches=%0d", n, mism);
    $display("ZRAD3_CONTROL planted_build_differs_on=%0d of %0d (0 would mean the TB is dead)",
             caught, n);
    $finish;
  end
endmodule
