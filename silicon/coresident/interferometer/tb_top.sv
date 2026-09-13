// Top-level sim: the full 72-plate article (NU=36). Clean run must self-cert (global_sticky=0) and
// the Q8 fringe must read coincident at the fold (fringe_ok=1). Per-unit fault detection is already
// proven in tb_interferometer; this confirms the tiled 36-unit top elaborates and runs clean.
`timescale 1ns/1ps
module tb_top;
  logic clk=0, rst, enable, global_sticky, fringe_ok;
  always #5 clk=~clk;
  interferometer_top #(.NU(36), .NB(7)) dut(.clk,.rst,.enable,.global_sticky,.fringe_ok);
  integer fails=0;
  initial begin
    rst=1; enable=0; @(posedge clk); @(posedge clk);
    rst=0; enable=1;
    repeat(40) @(posedge clk);
    #1;
    $display("TOP NU=36 (72 plates): global_sticky=%0d (want 0)  fringe_ok=%0d (want 1)", global_sticky, fringe_ok);
    if (global_sticky!==1'b0) begin $display("  FAIL: a unit self-cert fired on a clean run"); fails++; end
    if (fringe_ok    !==1'b1) begin $display("  FAIL: Q8 fringe not coincident at the fold across all units"); fails++; end
    if (fails==0) $display("\nRESULT: PASS  (72-plate article self-certs clean; fringe coincident)");
    else          $display("\nRESULT: FAIL  (%0d checks failed)", fails);
    $finish;
  end
endmodule
