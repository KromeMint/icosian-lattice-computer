`timescale 1ns/1ps
// CONTROL FOR `tick_cpu_fixlag`: does an ELABORATION-TIME lag apply the correct C^K through the FULL
// CPU datapath (two perm_inject_arms + the 840-bit view + the 120-node comparator), and is the ONLY
// loss the runtime dialability?
//
// ⛔ THE EXISTING `tb_tick_cpu.sv` CANNOT PASS AGAINST A FIXED BUILD, BY DESIGN. Its P2 is
//    `LAG 0; READ` expecting diff 0; in a KFIX=15 build `LAG` is an explicit no-op so the lag stays
//    15 and P2 reads 120. **That failure IS the functional cost, not a defect.** So the honest test
//    is a PAIR of fixed builds, each checked against the program it can actually run.
//
// PREDICTIONS, STATED BEFORE THE RUN:
//   K=15, READ                  -> res_diff = 120, z=0.  The fold is FIXED-POINT-FREE: C^15 = -I moves
//                                  every one of the 120 nodes, so ALL 120 must differ. A value other
//                                  than 120 means the fold is not what is being applied.
//   K=0,  READ                  -> res_diff = 0,   z=1.  Identity.
//   K=0,  INJECT 0,127 then READ-> res_diff = 1,   z=0.  EXACTLY ONE node perturbed. The original tb
//                                  only asserted >0; 1 is the sharper gate and 1 is what the datapath
//                                  owes (node 0 holds label 0, so writing 127 genuinely changes it).
//   K=3,  READ                  -> res_diff > 0.         C^3 is not the identity.
module tb_tick_cpu_fixlag;
  localparam int NB=7, IW=32, PA=8;
  logic clk=0, rst, run, prog_we; logic [PA-1:0] prog_addr; logic [IW-1:0] prog_wdata;
  always #5 clk=~clk;

  logic [7:0] d15, d0, d3; logic z15, z0, z3; logic h15, h0, h3;
  logic [PA-1:0] p15, p0, p3;
  tick_cpu_fixlag #(.NB(NB),.KFIX(15)) dut15 (.clk,.rst,.run,.prog_we,.prog_addr,.prog_wdata,
                                              .res_diff(d15),.z(z15),.pc(p15),.halted(h15));
  tick_cpu_fixlag #(.NB(NB),.KFIX(0))  dut0  (.clk,.rst,.run,.prog_we,.prog_addr,.prog_wdata,
                                              .res_diff(d0),.z(z0),.pc(p0),.halted(h0));
  tick_cpu_fixlag #(.NB(NB),.KFIX(3))  dut3  (.clk,.rst,.run,.prog_we,.prog_addr,.prog_wdata,
                                              .res_diff(d3),.z(z3),.pc(p3),.halted(h3));

  localparam STEP=4'd0,LAG=4'd1,INJECT=4'd2,READ=4'd3,JNZ=4'd4,JZ=4'd5,HALT=4'd6;
  function [IW-1:0] I(input [3:0] op,input [6:0] a,input [6:0] v,input [7:0] t);
    I = {op,a,v,t,6'd0};
  endfunction
  integer i, fails=0;

  task automatic load_prog(input [IW-1:0] q0,q1,q2);
    begin
      rst=1; run=0; prog_we=0; @(posedge clk); @(posedge clk);
      prog_we=1; prog_addr=0; prog_wdata=q0; @(posedge clk);
      prog_addr=1; prog_wdata=q1; @(posedge clk);
      prog_addr=2; prog_wdata=q2; @(posedge clk);
      prog_we=0;
      rst=0; @(posedge clk);
      run=1;
      for (i=0;i<200 && !h15;i=i+1) @(posedge clk);
      #1;
    end
  endtask

  initial begin
    // READ with no lag instruction at all -- the lag is whatever was elaborated.
    load_prog(I(READ,0,0,0), I(HALT,0,0,0), I(HALT,0,0,0));
    $display("K=15 READ : res_diff=%0d (want 120) z=%0d (want 0)", d15, z15);
    if (d15!==8'd120 || z15!==1'b0) begin $display("  FAIL"); fails++; end
    $display("K=0  READ : res_diff=%0d (want 0)   z=%0d (want 1)", d0, z0);
    if (d0!==8'd0 || z0!==1'b1)     begin $display("  FAIL"); fails++; end
    $display("K=3  READ : res_diff=%0d (want >0)  z=%0d (want 0)", d3, z3);
    if (d3===8'd0)                  begin $display("  FAIL"); fails++; end

    load_prog(I(INJECT,0,127,0), I(READ,0,0,0), I(HALT,0,0,0));
    $display("K=0  INJECT 0,127 then READ: res_diff=%0d (want 1) z=%0d (want 0)", d0, z0);
    if (d0!==8'd1 || z0!==1'b0)      begin $display("  FAIL"); fails++; end

    // The documented NARROWING, asserted rather than hidden: LAG must NOT change a fixed build.
    load_prog(I(LAG,0,0,0), I(READ,0,0,0), I(HALT,0,0,0));
    $display("K=15 with LAG 0 (no-op): res_diff=%0d (want STILL 120 -- LAG is inert)", d15);
    if (d15!==8'd120) begin $display("  FAIL: LAG changed a fixed build"); fails++; end

    if (fails==0) $display("\nRESULT: PASS  (elaboration-time lag applies the correct C^K; LAG is inert)");
    else          $display("\nRESULT: FAIL (%0d)", fails);
    $finish;
  end
endmodule
