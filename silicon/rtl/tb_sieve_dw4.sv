`timescale 1ns/1ps
// GENERATED. Full window [2,10000) -> expect count=1229 (=pi(NMAX)), chk=0x00270e. Survivors prime by construction.
module tb_sieve_dw4;
    logic clk=0; always #5 clk=~clk;
    logic rst, go; logic [23:0] count, chk; logic done;
    sieve_dw4 dut(.clk,.rst,.go,.count,.chk,.done);
    initial begin
        rst=1; go=0; repeat(3) @(negedge clk); rst=0; @(negedge clk); go=1; @(negedge clk); go=0;
        wait(done); @(negedge clk); #1;
        $display("deepwheel [2,10000): count=%0d (exp 1229)  chk=0x%06h (exp 0x00270e)  %s",
                 count, chk, (count==24'd1229 && chk==24'h00270e)?"PASS":"FAIL");
        $finish;
    end
endmodule
