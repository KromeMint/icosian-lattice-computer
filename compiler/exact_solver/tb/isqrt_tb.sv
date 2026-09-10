`timescale 1ns/1ps
module isqrt_tb;
    localparam int N = 32;
    logic [N-1:0]   x;
    logic [N/2-1:0] root;
    logic           perfect;
    isqrt #(.N(N)) dut(.x(x), .root(root), .perfect(perfect));

    integer i, fails=0;
    longint r, rr, r1;
    initial begin
        // sweep a dense low range + all perfect squares + some large values
        for (i=0; i<300000; i=i+1) begin
            x = i; #1;
            r  = root; rr = r*r; r1 = (r+1)*(r+1);
            if (!(rr <= i && i < r1))              begin fails=fails+1; $display("BAD root x=%0d root=%0d",i,root); end
            if (perfect !== (rr == i))             begin fails=fails+1; $display("BAD perfect x=%0d root=%0d perf=%0b",i,root,perfect); end
        end
        // spot-check large perfect squares
        for (i=0; i<200; i=i+1) begin
            x = (60000+i)*(60000+i); #1;
            if (root !== (60000+i) || !perfect)    begin fails=fails+1; $display("BAD bigsq x=%0d",x); end
        end
        if (fails==0) $display("ISQRT_TB: PASS (root & perfect-square correct over 0..300k + big squares)");
        else          $display("ISQRT_TB: FAIL (%0d)", fails);
        $finish;
    end
endmodule
