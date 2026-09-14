`timescale 1ns/1ps
// Write values at addressed nodes, CIRCULATE 30 ticks (C^30=I), recall at the same addresses.
// Confirms: persistence (values survive the circulation), recall (read back == written), self-cert.
module tb_memory;
    localparam int DW=8, N=12;
    logic clk=0; always #5 clk=~clk;
    logic rst; logic [1:0] mode; logic we; logic [1:0] a_bank; logic [4:0] a_cel; logic [DW-1:0] wd;
    logic [DW-1:0] rd; logic [6:0] node; logic in_alph;
    memory_top #(.DW(DW)) dut (.clk,.rst,.mode,.we,.a_bank,.a_cel,.wdata(wd),.rdata(rd),.node,.in_alph);
    // test addresses (bank,cel) and the value written to each
    logic [1:0] tb_[0:N-1]; logic [4:0] tc_[0:N-1]; logic [DW-1:0] tv_[0:N-1];
    integer i, errs, sticky;
    initial begin
        for (i=0;i<N;i=i+1) begin tb_[i]=i[1:0]; tc_[i]=(i*7)%30; tv_[i]=(8'hA0+i); end
        rst=1; mode=0; we=0; a_bank=0; a_cel=0; wd=0; @(negedge clk); @(negedge clk); rst=0;
        // WRITE
        for (i=0;i<N;i=i+1) begin
            @(negedge clk); mode=1; we=1; a_bank=tb_[i]; a_cel=tc_[i]; wd=tv_[i];
        end
        @(negedge clk); mode=0; we=0;
        // CIRCULATE 30 ticks
        for (i=0;i<30;i=i+1) begin @(negedge clk); mode=2; end
        @(negedge clk); mode=0;
        // READ back + verify
        errs=0; sticky=0;
        for (i=0;i<N;i=i+1) begin
            @(negedge clk); mode=3; a_bank=tb_[i]; a_cel=tc_[i]; #1;
            if (rd !== tv_[i]) errs=errs+1;
            if (!in_alph) sticky=sticky+1;
        end
        $display("memory_top: wrote %0d values, circulated 30 ticks (C^30=I), recalled at same addresses.", N);
        $display("  recall errors = %0d   self-cert (in_alph) fails = %0d", errs, sticky);
        $display("  VERDICT: %s -- write / persist-through-circulation / recall, memory in the geometry",
                 (errs==0 && sticky==0)?"PASS":"FAIL");
        $finish;
    end
endmodule
