`timescale 1ns/1ps
// GENERATED. Full window [2,10000000) -> expect count=664579 (=pi(NMAX)), chk=0x364394. Survivors prime by construction.
module tb_sieve_dw7;
    logic clk=0; always #5 clk=~clk;
    logic rst, go; logic [23:0] count, chk; logic done;
    sieve_dw7 dut(.clk,.rst,.go,.count,.chk,.done);
    initial begin
        rst=1; go=0; repeat(3) @(negedge clk); rst=0; @(negedge clk); go=1; @(negedge clk); go=0;
        wait(done); @(negedge clk); #1;
        $display("deepwheel [2,10000000): count=%0d (exp 664579)  chk=0x%06h (exp 0x364394)  %s",
                 count, chk, (count==24'd664579 && chk==24'h364394)?"PASS":"FAIL");
        $finish;
    end
endmodule
