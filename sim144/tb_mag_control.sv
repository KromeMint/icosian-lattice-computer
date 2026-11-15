`timescale 1ns/1ps
// THE CORRECTED CONTROL: a VALUE fault, not an out-of-range read.
// Last attempt read nj=120..127 past the 1080-word image; those return zeros, and zero is a LEGAL
// overlap (two orthogonal nodes, the 30-belt). So in_alph had nothing to catch -> control did not
// fire, and the test correctly FAILED. in_alph detects WRONG values, not ABSENT ones.
// Here one coefficient of node 37 is perturbed by +1, so a legal node pair yields an off-alphabet dot.
module tb_mag_control;
  logic [6:0] nj;
  logic signed [31:0] ga,gb,ba,bb; logic [2:0] gm,bm; logic ga_ok,ba_ok;
  magnitude_tap_const_0 #(.W(32)) good (.nj(nj), .dot_a(ga), .dot_b(gb), .mag(gm), .in_alph(ga_ok));
  magnitude_tap_bad_0   #(.W(32)) bad  (.nj(nj), .dot_a(ba), .dot_b(bb), .mag(bm), .in_alph(ba_ok));
  integer k, gdrop, bdrop; integer bad_nodes [0:127];
  initial begin
    gdrop=0; bdrop=0;
    for (k=0;k<120;k=k+1) begin
      nj=k[6:0]; #1;
      if (!ga_ok) gdrop=gdrop+1;
      if (!ba_ok) begin bdrop=bdrop+1; bad_nodes[bdrop-1]=k; end
    end
    $display("ONE COEFFICIENT OF NODE 37 PERTURBED BY +1");
    $display("  CLEAN image : in_alph dropped on %0d of 120 nodes   (must be 0)", gdrop);
    $display("  FAULTY image: in_alph dropped on %0d of 120 nodes   (must be > 0)", bdrop);
    if (bdrop>0) begin
      $write("  nodes flagged by the detector:");
      for (k=0;k<bdrop;k=k+1) $write(" %0d", bad_nodes[k]);
      $display("");
    end
    $display("");
    if (gdrop==0 && bdrop>0) $display("RESULT: PASS -- CONTROL FIRED. in_alph detects a value fault.");
    else                     $display("RESULT: FAIL -- gdrop=%0d bdrop=%0d", gdrop, bdrop);
    $finish;
  end
endmodule
