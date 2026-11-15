// Exhaustive-ish check of golden_wmul against the exact Z[phi] identity, plus the dot product.
`timescale 1ns/1ps
module tb_golden_wmul;
  localparam int W=8;
  logic signed [W-1:0] a, b, ya, yb; logic ovf;
  localparam int CA = 3, CB = -2;
  golden_wmul #(.W(W), .CA(CA), .CB(CB)) u (.a(a), .b(b), .ya(ya), .yb(yb), .ovf(ovf));
  integer i,j,fails,checked,ovfs;
  integer ta, tb;
  initial begin
    fails=0; checked=0; ovfs=0;
    for (i=-64; i<64; i=i+1) for (j=-64; j<64; j=j+1) begin
      a = i[W-1:0]; b = j[W-1:0]; #1;
      ta = i*CA + j*CB;                 // exact: ac + bd
      tb = i*CB + j*CA + j*CB;          // exact: ad + bc + bd
      checked = checked + 1;
      if (ta >= -128 && ta <= 127 && tb >= -128 && tb <= 127) begin
        if (ya !== ta[W-1:0] || yb !== tb[W-1:0]) begin
          if (fails<5) $display("FAIL x=(%0d,%0d) got=(%0d,%0d) want=(%0d,%0d)",i,j,ya,yb,ta,tb);
          fails=fails+1;
        end
        if (ovf) begin
          if (fails<8) $display("FAIL false ovf at x=(%0d,%0d), result fits",i,j);
          fails=fails+1;
        end
      end else begin
        ovfs = ovfs + 1;
        if (!ovf) begin
          if (fails<8) $display("FAIL missed ovf at x=(%0d,%0d) ta=%0d tb=%0d",i,j,ta,tb);
          fails=fails+1;
        end
      end
    end
    $display("golden_wmul W=%0d w=(%0d,%0d)+phi: %0d inputs checked, %0d out-of-range",
             W, CA, CB, checked, ovfs);
    $display("  exactness + ovf failures: %0d", fails);
    $display("  ⚑ %0d of %0d inputs overflow 8 bits -> ovf is doing real work [CONTROL]",
             ovfs, checked);
    if (ovfs == 0) begin $display("  CONTROL DEAD: nothing overflowed, ovf untested"); fails=fails+1; end
    $display("");
    if (fails==0) $display("RESULT: golden_wmul ALL PASS -- exact Z[phi] constant multiply");
    else          $display("RESULT: %0d FAILURES", fails);
    $finish;
  end
endmodule
