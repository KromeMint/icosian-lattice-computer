`timescale 1ns/1ps
// Verify the recurrence sieve core over [2,8642): expect count=1664, chk=0x086f (the 2,3,5,7,11,13 target).
// Reset held LOW (the silicon condition) -> relies purely on the FF-INIT seeds.
module tb_sieve_recur;
    logic clk=0; always #5 clk=~clk;
    logic rst, go; logic [13:0] count; logic [15:0] chk; logic done;
    sieve_recur_core #(.N0(2), .NMAX(8642), .NTICKS(289)) dut (.clk,.rst,.go,.count,.chk,.done);
    initial begin
        rst=0; go=0;
        repeat(4) @(negedge clk);
        @(negedge clk); go=1; @(negedge clk); go=0;
        wait(done); @(negedge clk); #1;
        $display("recurrence sieve [2,8642):  count=%0d (exp 1664)   chk=0x%04h (exp 0x086f)   %s",
                 count, chk, (count==14'd1664 && chk==16'h086f) ? "PASS" : "FAIL");
        $finish;
    end
endmodule
