`timescale 1ns/1ps
// Verify the forward/inverse perm_cpu pair + on-die composition self-cert.
//  A: W = 5.17   (SETI r0,5; SETI r1,17; MUL r0,r1; HALT)
//  B: W^-1 = 17^-1.5^-1  (SETI r0,17; INV r0; SETI r1,5; INV r1; MUL r0,r1; HALT)  -> compose_ok=1
//  NEG CONTROL: B' drops one INV -> not the inverse -> compose_ok=0, sticky_bad=1.
module tb_perm_inv_pair;
  localparam int NB=7, IW=32, PA=8;
  logic clk=0, rst, run;
  logic a_we; logic [PA-1:0] a_addr; logic [IW-1:0] a_wdata;
  logic b_we; logic [PA-1:0] b_addr; logic [IW-1:0] b_wdata;
  logic [NB-1:0] r0_a, r0_b; logic a_halted, b_halted, compose_ok, sticky_bad;
  always #5 clk=~clk;
  perm_inv_pair #(.NB(NB)) dut(.clk,.rst,.run,.a_we,.a_addr,.a_wdata,.b_we,.b_addr,.b_wdata,
     .r0_a,.r0_b,.a_halted,.b_halted,.compose_ok,.sticky_bad);

  localparam SETI=4'd0,MOV=4'd1,MUL=4'd2,INV=4'd3,FOLD=4'd4,TICK=4'd5,CMP=4'd6,JMP=4'd7,JEQ=4'd8,JNE=4'd9,HALT=4'd10;
  function [IW-1:0] I(input [3:0] op,input [2:0] rd,input [2:0] rs,input [6:0] imm,input [7:0] tgt);
    I = {op,rd,rs,imm,tgt,7'd0};
  endfunction
  integer fails=0, c;

  // program images
  logic [IW-1:0] PA_img [0:7];   // forward W
  logic [IW-1:0] PB_img [0:7];   // inverse W^-1
  logic [IW-1:0] PBbad[0:7];     // wrong inverse
  task automatic loadrun(input logic bad);
    integer k;
    begin
      rst=1; run=0; a_we=0; b_we=0; @(posedge clk); @(posedge clk);
      for (k=0;k<8;k=k+1) begin
        a_we<=1; a_addr<=k[PA-1:0]; a_wdata<=PA_img[k];
        b_we<=1; b_addr<=k[PA-1:0]; b_wdata<=(bad?PBbad[k]:PB_img[k]);
        @(posedge clk);
      end
      a_we<=0; b_we<=0; rst=0; @(posedge clk);
      run=1; c=0;
      while (!(a_halted && b_halted) && c<400) begin @(posedge clk); c=c+1; end
      #1;
    end
  endtask

  integer j;
  initial begin
    // forward W = 5 . 17
    PA_img[0]=I(SETI,0,0,5,0);  PA_img[1]=I(SETI,1,0,17,0); PA_img[2]=I(MUL,0,1,0,0);
    PA_img[3]=I(HALT,0,0,0,0);  for(j=4;j<8;j=j+1) PA_img[j]=I(HALT,0,0,0,0);
    // inverse W^-1 = 17^-1 . 5^-1
    PB_img[0]=I(SETI,0,0,17,0); PB_img[1]=I(INV,0,0,0,0);   PB_img[2]=I(SETI,1,0,5,0);
    PB_img[3]=I(INV,1,0,0,0);   PB_img[4]=I(MUL,0,1,0,0);   PB_img[5]=I(HALT,0,0,0,0);
    for(j=6;j<8;j=j+1) PB_img[j]=I(HALT,0,0,0,0);
    // BAD inverse: drop the INV on r0 -> 17 . 5^-1  (not the inverse)
    PBbad[0]=I(SETI,0,0,17,0);  PBbad[1]=I(SETI,1,0,5,0);   PBbad[2]=I(INV,1,0,0,0);
    PBbad[3]=I(MUL,0,1,0,0);    PBbad[4]=I(HALT,0,0,0,0);   for(j=5;j<8;j=j+1) PBbad[j]=I(HALT,0,0,0,0);

    loadrun(1'b0);
    $display("GOOD: r0_A=%0d r0_B=%0d compose_ok=%0d(want1) sticky_bad=%0d(want0)", r0_a, r0_b, compose_ok, sticky_bad);
    if (compose_ok!==1'b1) begin $display("  FAIL: forward/inverse did not compose to E"); fails++; end
    if (sticky_bad!==1'b0) begin $display("  FAIL: sticky fired on a valid inverse"); fails++; end

    loadrun(1'b1);   // negative control
    $display("NEG : r0_A=%0d r0_B=%0d compose_ok=%0d(want0) sticky_bad=%0d(want1)", r0_a, r0_b, compose_ok, sticky_bad);
    if (compose_ok!==1'b0) begin $display("  FAIL: wrong inverse passed as valid"); fails++; end
    if (sticky_bad!==1'b1) begin $display("  FAIL: sticky did not fire on wrong inverse"); fails++; end

    if (fails==0) $display("\nRESULT: PASS  (forward/inverse perm_cpu pair composes to E; control fires)");
    else          $display("\nRESULT: FAIL (%0d)", fails);
    $finish;
  end
endmodule
