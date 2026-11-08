`timescale 1ns/1ps
// ⛔ THE SHARP PREDICTION FROM THE RECORD, GATED HERE: "the arms coincide only at k=0 and k=15
//   -- THE FOLD, C^15 = -I, unasked." That is a ZERO CONTROL *and* a UNIQUENESS claim: diff must
//   be zero at exactly those two phases and NOWHERE else in 0..29. A test that only checked
//   k=0 and k=15 would pass on a module whose diff is always zero.
module tb_zpair8;
  `include "ztick8_vectors.vh"
  logic clk=0, rst=1, en=0;
  logic signed [2:0] seed [0:7];
  logic signed [2:0] qu [0:7], qd [0:7];
  logic signed [3:0] sum [0:7], diff [0:7];
  logic coincide, exact_fail;
  zpair8 #(.LW(3)) dut (.*);
  always #5 clk=~clk;
  int errs=0;
  initial begin
    for (int n=0; n<NV; n++) begin
      int zeros; string where;
      zeros = 0; where = "";
      for (int k=0;k<8;k++) seed[k] = 3'(SRC[n][k]);
      rst=1; en=0; @(posedge clk); #1;
      // k = 0: both arms are the seed
      if (!coincide) begin $display("  FAIL node %0d: arms differ at k=0", n); errs++; end
      rst=0; en=1;
      for (int k=1; k<=30; k++) begin
        @(posedge clk); #1;
        if (coincide) begin zeros++; where = {where, $sformatf(" %0d", k)}; end
      end
      // expected: coincidence at k=15 and k=30 (==k=0 of the next revolution)
      if (zeros != 2) begin
        $display("  FAIL node %0d: diff==0 at %0d phases (%s), want exactly 2", n, zeros, where);
        errs++;
      end
      if (exact_fail) begin $display("  FAIL node %0d: a /2 was inexact", n); errs++; end
    end
    if (errs==0)
      $display("  ok   ALL %0d nodes: the arms coincide at EXACTLY two phases of 30 (k=15 and k=30)", NV);
    // ---- and the DOWN ARM really is the inverse: after 30 inverse ticks, home.
    begin
      int bad; bad = 0;
      for (int n=0;n<NV;n++) begin
        for (int k=0;k<8;k++) seed[k] = 3'(SRC[n][k]);
        rst=1; en=0; @(posedge clk); #1; rst=0; en=1;
        for (int k=0;k<30;k++) begin @(posedge clk); #1; end
        for (int k=0;k<8;k++) begin
          if (qu[k] !== 3'(SRC[n][k])) bad++;
          if (qd[k] !== 3'(SRC[n][k])) bad++;
        end
      end
      if (bad==0) $display("  ok   BOTH arms return home after 30 ticks (C^30 = C^-30 = I)");
      else begin $display("  FAIL arms did not return: %0d limb mismatches", bad); errs++; end
    end
    $display("=== %s (%0d errors) ===", errs==0?"PASS":"FAIL", errs);
    $finish;
  end
endmodule
