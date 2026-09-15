`timescale 1ns/1ps
// Two engines (left + chiral-right) run CONCURRENTLY on the same clock; combined result must equal the
// single-engine full window [2,8642) = 1664 / 0x086f, and both must finish in K=144 ticks (2x throughput
// vs the 288-tick single engine). Also runs a single 288-tick reference engine to time the speedup.
module tb_sieve_twoengine;
    logic clk=0; always #5 clk=~clk;
    logic rst, go;

    logic [13:0] cL,cR,cS; logic [15:0] kL,kR,kS; logic dL,dR,dS;
    sieve_twoengine_core #(.ENGINE(0),.NMAX(8642),.NTICKS_HALF(144)) L (.clk,.rst,.go,.count(cL),.chk(kL),.done(dL));
    sieve_twoengine_core #(.ENGINE(1),.NMAX(8642),.NTICKS_HALF(144)) R (.clk,.rst,.go,.count(cR),.chk(kR),.done(dR));
    // single full engine (base seeds, 288 ticks) for the timing reference
    sieve_twoengine_core #(.ENGINE(0),.NMAX(8642),.NTICKS_HALF(288)) S (.clk,.rst,.go,.count(cS),.chk(kS),.done(dS));

    integer t2, ts, tk; logic seen2, seenS;
    initial begin
        rst=1; go=0; t2=0; ts=0; tk=0; seen2=0; seenS=0;
        repeat(3) @(negedge clk); rst=0; @(negedge clk); go=1;
        // count clocks to each completion
        while (!(seen2 && seenS)) begin
            @(negedge clk); tk=tk+1;
            if ((dL&&dR) && !seen2) begin t2=tk; seen2=1; end
            if (dS && !seenS)       begin ts=tk; seenS=1; end
        end
        #1;
        $display("two-engine  L: count=%0d chk=0x%04h   R: count=%0d chk=0x%04h", cL,kL,cR,kR);
        $display("COMBINED    count=%0d  chk=0x%04h   (exp 1664 / 0x086f)  %s",
                 cL+cR, kL^kR, (cL+cR==14'd1664 && (kL^kR)==16'h086f)?"CORRECT":"WRONG");
        $display("single      count=%0d chk=0x%04h   (exp 1664 / 0x086f)", cS,kS);
        $display("TIMING      two-engine done @%0d clks   single @%0d clks   speedup=%0.2fx", t2, ts, 1.0*ts/t2);
        $display("TWO-ENGINE %s", (cL+cR==14'd1664 && (kL^kR)==16'h086f && cS==14'd1664 && t2*2<=ts+2)?"PASS":"FAIL");
        $finish;
    end
endmodule
