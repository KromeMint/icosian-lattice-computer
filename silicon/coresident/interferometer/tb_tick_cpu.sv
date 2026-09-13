`timescale 1ns/1ps
// tick_cpu ISA smoke test: load tiny programs, run to HALT, check the comparator result.
//  P1 fold    : LAG 15; READ; HALT   -> diff 120 (base vs C^15 base = antipode), z=0
//  P2 ident   : LAG 0;  READ; HALT   -> diff 0   (base vs C^0 base), z=1
//  P3 inject  : INJECT 0,127; READ; HALT (lag=0) -> diff>0 (inject arm perturbed), z=0
module tb_tick_cpu;
  localparam int NB=7, IW=32, PA=8;
  logic clk=0, rst, run, prog_we; logic [PA-1:0] prog_addr; logic [IW-1:0] prog_wdata;
  logic [7:0] res_diff; logic z; logic [PA-1:0] pc; logic halted;
  always #5 clk=~clk;
  tick_cpu #(.NB(NB)) dut(.clk,.rst,.run,.prog_we,.prog_addr,.prog_wdata,.res_diff,.z,.pc,.halted);

  localparam STEP=4'd0,LAG=4'd1,INJECT=4'd2,READ=4'd3,JNZ=4'd4,JZ=4'd5,HALT=4'd6;
  function [IW-1:0] I(input [3:0] op,input [6:0] a,input [6:0] v,input [7:0] t);
    I = {op,a,v,t,6'd0};
  endfunction
  integer i, fails=0;

  task automatic load_prog(input [IW-1:0] p0,p1,p2);
    begin
      rst=1; run=0; prog_we=0; @(posedge clk); @(posedge clk);
      // write program while in reset
      prog_we=1; prog_addr=0; prog_wdata=p0; @(posedge clk);
      prog_addr=1; prog_wdata=p1; @(posedge clk);
      prog_addr=2; prog_wdata=p2; @(posedge clk);
      prog_we=0;
      rst=0; @(posedge clk);          // load pulse (arms load seed)
      run=1;
      for (i=0;i<200 && !halted;i=i+1) @(posedge clk);
      #1;
    end
  endtask

  initial begin
    load_prog(I(LAG,15,0,0), I(READ,0,0,0), I(HALT,0,0,0));
    $display("P1 fold  : res_diff=%0d (want 120)  z=%0d (want 0)", res_diff, z);
    if (res_diff!=120) begin $display("  FAIL"); fails++; end

    load_prog(I(LAG,0,0,0), I(READ,0,0,0), I(HALT,0,0,0));
    $display("P2 ident : res_diff=%0d (want 0)    z=%0d (want 1)", res_diff, z);
    if (res_diff!=0 || z!==1'b1) begin $display("  FAIL"); fails++; end

    load_prog(I(INJECT,0,127,0), I(READ,0,0,0), I(HALT,0,0,0));
    $display("P3 inject: res_diff=%0d (want >0)   z=%0d (want 0)", res_diff, z);
    if (res_diff==0) begin $display("  FAIL"); fails++; end

    if (fails==0) $display("\nRESULT: PASS  (tick_cpu ISA: LAG/READ/INJECT/HALT drive the datapath)");
    else          $display("\nRESULT: FAIL (%0d)", fails);
    $finish;
  end
endmodule
