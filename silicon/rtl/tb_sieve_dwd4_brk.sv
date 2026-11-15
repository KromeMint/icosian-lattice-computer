`timescale 1ns/1ps
// GENERATED. Window [2,10000) -> expect count=1229 (=pi(NMAX)), chk=0x00270e.
// Oracle is the SAME reference recurrence gen_deepwheel.py bakes, so a wrong de-duplication
// algebra shows up here as a count/chk mismatch, not as a silent pass.
module tb_sieve_dwd4_brk;
    logic clk=0; always #5 clk=~clk;
    logic rst, go; logic [23:0] count, chk; logic done;
    sieve_dwd4_brk dut(.clk,.rst,.go,.count,.chk,.done);
    initial begin
        rst=1; go=0; repeat(3) @(negedge clk); rst=0; @(negedge clk); go=1; @(negedge clk); go=0;
        wait(done); @(negedge clk); #1;
        $display("dwd [2,10000): count=%0d (exp 1229)  chk=0x%06h (exp 0x00270e)  %s",
                 count, chk, (count==24'd1229 && chk==24'h00270e)?"PASS":"FAIL");
        $finish;
    end
endmodule
