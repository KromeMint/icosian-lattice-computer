`timescale 1ns/1ps
// Step 3: verify all FOUR CPUs run co-resident, read out through the ONE narrow status word.
//  perm fwd W=5.17, perm inv W^-1 -> compose_ok=1 ; tick LAG15;READ -> diff120 ; reg factorial(5)=120.
module tb_coresident;
  localparam int NB=7, IW=32, PA=8, W=32;
  logic clk=0, rst, run;
  logic pa_we,pb_we,tk_we,rg_we; logic [PA-1:0] pa_addr,pb_addr,tk_addr,rg_addr;
  logic [IW-1:0] pa_wdata,pb_wdata,tk_wdata,rg_wdata; logic [4:0] rg_out_sel;
  logic [31:0] status;
  always #5 clk=~clk;
  coresident_complex #(.NB(NB)) dut(.clk,.rst,.run,
    .pa_we,.pa_addr,.pa_wdata,.pb_we,.pb_addr,.pb_wdata,
    .tk_we,.tk_addr,.tk_wdata,.rg_we,.rg_addr,.rg_wdata,.rg_out_sel,.status);

  localparam SETI=4'd0,MUL=4'd2,INV=4'd3,HALT=4'd10;
  localparam T_LAG=4'd1,T_READ=4'd3,T_HALT=4'd6;
  function [IW-1:0] Ip(input [3:0] op,input [2:0] rd,input [2:0] rs,input [6:0] imm);
    Ip={op,rd,rs,imm,8'd0,7'd0}; endfunction
  function [IW-1:0] It(input [3:0] op,input [6:0] a,input [6:0] v);
    It={op,a,v,8'd0,6'd0}; endfunction

  logic [IW-1:0] Areg[0:7], Breg[0:7], Treg[0:7], Rimg[0:15];
  integer k, c, fails=0;
  initial begin
    // perm forward W=5.17
    Areg[0]=Ip(SETI,0,0,5); Areg[1]=Ip(SETI,1,0,17); Areg[2]=Ip(MUL,0,1,0); Areg[3]=Ip(HALT,0,0,0);
    for(k=4;k<8;k=k+1) Areg[k]=Ip(HALT,0,0,0);
    // perm inverse W^-1=17^-1.5^-1
    Breg[0]=Ip(SETI,0,0,17);Breg[1]=Ip(INV,0,0,0);Breg[2]=Ip(SETI,1,0,5);Breg[3]=Ip(INV,1,0,0);
    Breg[4]=Ip(MUL,0,1,0); Breg[5]=Ip(HALT,0,0,0); for(k=6;k<8;k=k+1) Breg[k]=Ip(HALT,0,0,0);
    // tick LAG15;READ;HALT
    Treg[0]=It(T_LAG,15,0);Treg[1]=It(T_READ,0,0);Treg[2]=It(T_HALT,0,0);
    for(k=3;k<8;k=k+1) Treg[k]=It(T_HALT,0,0);
    // reg factorial program
    $readmemh("prog_fact.hex", Rimg);

    rst=1; run=0; pa_we=0;pb_we=0;tk_we=0;rg_we=0; rg_out_sel=5'd1; @(posedge clk); @(posedge clk);
    for (k=0;k<8;k=k+1) begin
      pa_we<=1;pa_addr<=k[PA-1:0];pa_wdata<=Areg[k];
      pb_we<=1;pb_addr<=k[PA-1:0];pb_wdata<=Breg[k];
      tk_we<=1;tk_addr<=k[PA-1:0];tk_wdata<=Treg[k];
      @(posedge clk);
    end
    for (k=0;k<16;k=k+1) begin rg_we<=1;rg_addr<=k[PA-1:0];rg_wdata<=Rimg[k]; @(posedge clk); end
    pa_we<=0;pb_we<=0;tk_we<=0;rg_we<=0; rst=0; @(posedge clk);
    run=1; c=0;
    while (!(status[3]&&status[2]&&status[5]&&status[7]) && c<600) begin @(posedge clk); c=c+1; end
    #1;
    $display("CO-RESIDENT status=%08x  (cyc=%0d)", status, c);
    $display("  perm: compose_ok=%0d(1) sticky=%0d(0) A_halt=%0d B_halt=%0d", status[0],status[1],status[3],status[2]);
    $display("  tick: halted=%0d z=%0d diff=%0d(120)", status[5],status[4],status[22:15]);
    $display("  reg : halted=%0d z=%0d result=%0d(120)", status[7],status[6],status[31:23]);
    if (status[0]!==1'b1) begin $display("  FAIL perm compose"); fails++; end
    if (status[1]!==1'b0) begin $display("  FAIL perm sticky"); fails++; end
    if (status[22:15]!=8'd120) begin $display("  FAIL tick diff"); fails++; end
    if (status[31:23]!=9'd120) begin $display("  FAIL reg factorial"); fails++; end
    if (fails==0) $display("\nRESULT: PASS  (four CPUs co-resident, one narrow status word, all verdicts correct)");
    else          $display("\nRESULT: FAIL (%0d)", fails);
    $finish;
  end
endmodule
