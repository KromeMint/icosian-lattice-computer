`timescale 1ns/1ps
// GENERATED. Window [2,1000000) -> expect count=78498 (=pi(NMAX)), chk=0x045507.
// Oracle is the SAME reference recurrence gen_deepwheel.py bakes, so a wrong de-duplication
// algebra shows up here as a count/chk mismatch, not as a silent pass.
module tb_sieve_dwd6;
    logic clk=0; always #5 clk=~clk;
    logic rst, go; logic [23:0] count, chk; logic done;
    sieve_dwd6 dut(.clk,.rst,.go,.count,.chk,.done);
    initial begin
        rst=1; go=0; repeat(3) @(negedge clk); rst=0; @(negedge clk); go=1; @(negedge clk); go=0;
        wait(done); @(negedge clk); #1;
        $display("dwd [2,1000000): count=%0d (exp 78498)  chk=0x%06h (exp 0x045507)  %s",
                 count, chk, (count==24'd78498 && chk==24'h045507)?"PASS":"FAIL");
        $finish;
    end
endmodule
