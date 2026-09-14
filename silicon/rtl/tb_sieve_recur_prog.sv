`timescale 1ns/1ps
// Verify the PROGRAMMABLE recurrence core sweeps runtime `nmax` on ONE instance (the silicon proof in sim):
// re-arm via go=0 between runs; reset held LOW (the silicon condition). Golden (count,chk,ticks) from the
// software oracle:  8642->1664/0x00086f/288   30002->5761/0x004046/1000   300002->57547/0x00162c/10000.
module tb_sieve_recur_prog;
    logic clk=0; always #5 clk=~clk;
    logic rst, go; logic [23:0] nmax, count, chk, ticks; logic done;
    sieve_recur_prog_core dut (.clk,.rst,.go,.nmax,.count,.chk,.ticks,.done);

    int fails = 0;
    task automatic run_window(input [23:0] nm, input [23:0] ec, input [23:0] ek, input [23:0] et);
        @(negedge clk); nmax = nm; go = 1;
        wait(done); @(negedge clk); #1;
        $display("nmax=%0d  count=%0d (exp %0d)  chk=0x%06h (exp 0x%06h)  ticks=%0d (exp %0d)  %s",
                 nm, count, ec, chk, ek, ticks, et,
                 (count==ec && chk==ek && ticks==et) ? "PASS" : "FAIL");
        if (!(count==ec && chk==ek && ticks==et)) fails++;
        go = 0; @(negedge clk); @(negedge clk);   // re-arm: back to S_WAIT
    endtask

    initial begin
        rst=0; go=0; nmax=0;
        repeat(4) @(negedge clk);
        run_window(24'd8642,   24'd1664,  24'h00086f, 24'd288);
        run_window(24'd30002,  24'd5761,  24'h004046, 24'd1000);
        run_window(24'd300002, 24'd57547, 24'h00162c, 24'd10000);
        // prove re-run of an earlier window on the SAME instance reproduces exactly:
        run_window(24'd8642,   24'd1664,  24'h00086f, 24'd288);
        $display("PROGRAMMABLE-SWEEP %s (%0d failures)", (fails==0)?"PASS":"FAIL", fails);
        $finish;
    end
endmodule
