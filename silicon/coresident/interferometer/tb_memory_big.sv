`timescale 1ns/1ps
// Larger + complex payload: 32-bit words, full 120-address image (ASCII message + golden-hash pattern),
// circulated 3 full periods (90 ticks), recalled bit-exact and the message decoded.
module tb_memory_big;
    localparam int DW=32;
    logic clk=0; always #5 clk=~clk;
    logic rst; logic [1:0] mode; logic we; logic [1:0] a_bank; logic [4:0] a_cel; logic [DW-1:0] wd;
    logic [DW-1:0] rd; logic [6:0] node; logic in_alph;
    memory_top #(.DW(DW)) dut (.clk,.rst,.mode,.we,.a_bank,.a_cel,.wdata(wd),.rdata(rd),.node,.in_alph);

    string S = "ICOSIAN MEMORY LIVES IN THE GEOMETRY AND PERSISTS THROUGH THE FOLD";
    logic [31:0] img [0:119];
    integer i,b,k,NW,slen,errs,sticky; byte ch;

    initial begin
        // build the image procedurally: message packed 4 chars/word, rest = golden-ratio hash
        slen = S.len(); NW = (slen+3)/4;
        for (i=0;i<120;i=i+1) img[i] = i * 32'h9E3779B1;      // hash pattern default
        for (i=0;i<NW;i=i+1) begin
            img[i] = 32'h0;
            for (b=0;b<4;b++) begin
                k = i*4+b; ch = (k<slen) ? S[k] : " ";
                img[i] = (img[i] << 8) | {24'h0, ch};
            end
        end
        $display("encode check: img[0]=%08h ('%c%c%c%c')", img[0], img[0][31:24],img[0][23:16],img[0][15:8],img[0][7:0]);

        rst=1; mode=0; we=0; a_bank=0; a_cel=0; wd=0; @(negedge clk); @(negedge clk); rst=0;
        for (i=0;i<120;i=i+1) begin @(negedge clk); mode=1; we=1; a_bank=(i/30); a_cel=(i%30); wd=img[i]; end
        @(negedge clk); mode=0; we=0;
        for (i=0;i<90;i=i+1) begin @(negedge clk); mode=2; end          // circulate 3 periods
        @(negedge clk); mode=0;
        errs=0; sticky=0;
        for (i=0;i<120;i=i+1) begin
            @(negedge clk); mode=3; a_bank=(i/30); a_cel=(i%30); #1;
            if (rd !== img[i]) errs=errs+1;
            if (!in_alph) sticky=sticky+1;
        end
        $write("  recalled message: \"");
        for (i=0;i<NW;i=i+1) begin
            @(negedge clk); mode=3; a_bank=(i/30); a_cel=(i%30); #1;
            for (b=0;b<4;b++) begin ch = rd[8*(3-b) +: 8]; if (ch>=" " && ch<8'h7f) $write("%c", ch); end
        end
        $write("\"\n");
        $display("memory_top BIG: 120 x 32-bit image, 90 ticks (3 periods), recalled.");
        $display("  bit-exact recall errors = %0d   self-cert fails = %0d", errs, sticky);
        $display("  VERDICT: %s -- larger + complex data stored and recalled through the geometry",
                 (errs==0 && sticky==0)?"PASS":"FAIL");
        $finish;
    end
endmodule
