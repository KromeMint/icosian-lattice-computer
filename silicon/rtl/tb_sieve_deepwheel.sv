`timescale 1ns/1ps
// GENERATED. Full window [2,1000000) -> expect count=78498 (=pi(NMAX)), chk=0x045507. Survivors prime by construction.
module tb_sieve_deepwheel;
    logic clk=0; always #5 clk=~clk;
    logic rst, go; logic [23:0] count, chk; logic done;
    sieve_deepwheel_core dut(.clk,.rst,.go,.count,.chk,.done);
    initial begin
        rst=1; go=0; repeat(3) @(negedge clk); rst=0; @(negedge clk); go=1; @(negedge clk); go=0;
        wait(done); @(negedge clk); #1;
        $display("deepwheel [2,1000000): count=%0d (exp 78498)  chk=0x%06h (exp 0x045507)  %s",
                 count, chk, (count==24'd78498 && chk==24'h045507)?"PASS":"FAIL");
        $finish;
    end
endmodule
