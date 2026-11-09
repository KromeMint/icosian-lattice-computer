`timescale 1ns/1ps
// ⛔ ORACLE GENERATED FROM THE EXACT INTEGER MODEL (plate1's qmul + zmul), not typed.
// ⛔ PLANTED FAULT RUNS FIRST -- a testbench that has never failed proves nothing.
module tb_zpairform;
  `include "zpairform_vectors.vh"
  localparam int LW=3, W=18, WS=10;
  logic clk=0, rst=1, en=0;
  logic signed [LW-1:0] seed [0:7];
  logic signed [W-1:0]  num  [0:7];
  logic exact_fail;
  zpairform #(.LW(LW),.W(W),.SA(867),.SB(97),.WS(WS)) dut (.*);
  always #5 clk=~clk;
  int errs=0, nchk=0;
  initial begin
    // ---- 0. PLANTED FAULT
    begin
      int caught; caught=0;
      for (int k=0;k<8;k++) seed[k] = LW'(SEEDV[0][k]);
      rst=1; en=0; @(posedge clk); #1;
      for (int k=0;k<8;k++) if (num[k] !== W'(NUMV[0][k] + 1)) caught=1;
      if (caught) $display("  ok   PLANTED FAULT: a wrong expectation is detected");
      else begin $display("  FAIL PLANTED FAULT: checker cannot tell right from wrong"); errs++; end
    end
    // ---- 1. ALL SEEDS, ALL 30 TICKS, against the exact oracle
    for (int s=0; s<NSEED; s++) begin
      for (int k=0;k<8;k++) seed[k] = LW'(SEEDV[s][k]);
      rst=1; en=0; @(posedge clk); #1;
      for (int t=0; t<NTICK; t++) begin
        for (int k=0;k<8;k++) begin
          nchk++;
          if (num[k] !== W'(NUMV[s*NTICK+t][k])) begin
            if (errs<6) $display("  FAIL seed%0d tick%0d limb%0d: got %0d want %0d",
                                 s,t,k,num[k],NUMV[s*NTICK+t][k]);
            errs++;
          end
        end
        rst=0; en=1; @(posedge clk); #1;
      end
    end
    if (errs==0)
      $display("  ok   COMPLETE PAIR FORM matches the exact integer model: %0d limb checks", nchk);
    if (exact_fail) begin $display("  FAIL exact_fail asserted (ovf or inexact /2)"); errs++; end
    else $display("  ok   exact_fail NEVER asserted -- no overflow, every /2 exact");
    $display("=== %s (%0d errors) ===", errs==0?"PASS":"FAIL", errs);
    $finish;
  end
endmodule
