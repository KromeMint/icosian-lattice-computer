`timescale 1ns/1ps
// Golden-vector check for the tick-hash fingerprint (must match the Python model bit-exactly).
// V1 (2 words) -> 0xFBB5E811827B9614 ; V2 (3 words) -> 0xD4A9F6B2C796C877
module tb_tick_hash;
    logic clk=0; always #5 clk=~clk;
    logic rst, start, in_valid, in_last; logic [63:0] in_word; logic out_valid; logic [63:0] out_hash;
    tick_hash_core dut(.clk,.rst,.start,.in_valid,.in_last,.in_word,.out_valid,.out_hash);

    int fails=0;
    task automatic run(input logic [63:0] w[], input logic [63:0] exp, input string name);
        @(negedge clk); start=1; @(negedge clk); start=0;
        for (int i=0;i<w.size();i++) begin
            in_valid=1; in_word=w[i]; in_last=(i==w.size()-1); @(negedge clk);
        end
        in_valid=0; in_last=0;
        wait(out_valid); #1;
        $display("%s -> 0x%016h (exp 0x%016h)  %s", name, out_hash, exp, (out_hash===exp)?"PASS":"FAIL");
        if (out_hash!==exp) fails++;
        @(negedge clk);
    endtask

    logic [63:0] v1[]; logic [63:0] v2[];
    initial begin
        rst=1; start=0; in_valid=0; in_last=0; repeat(3) @(negedge clk); rst=0;
        v1='{64'h1122334455667788, 64'h99AABBCCDDEEFF00};
        v2='{64'hDEADBEEFCAFEBABE, 64'h0123456789ABCDEF, 64'hFEDCBA9876543210};
        run(v1, 64'hFBB5E811827B9614, "V1(2w)");
        run(v2, 64'hD4A9F6B2C796C877, "V2(3w)");
        $display("TICK-HASH %s", (fails==0)?"PASS":"FAIL");
        $finish;
    end
endmodule
