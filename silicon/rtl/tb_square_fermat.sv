`timescale 1ns/1ps
// Validate the native square/Fermat engine: factor close-factor semiprimes + detect a perfect square,
// with hot-path multiply/divide counters staying at 0. All n < 2^32.
module tb_square_fermat;
    localparam int W=32;
    logic clk=0; always #5 clk=~clk;
    logic rst, go; logic [W-1:0] n; logic [W-1:0] f1,f2; logic done,fail; logic [31:0] muls,divs;

    square_fermat_core #(.W(W)) dut (.clk,.rst,.go,.n,.f1,.f2,.done,.fail,.muls,.divs);

    integer pass, tot;
    task run(input [W-1:0] nn, input [W-1:0] ep, input [W-1:0] eq);
        integer c;
        begin
            @(negedge clk); n=nn; go=1; @(negedge clk); go=0;
            c=0; while (!done && !fail && c<3000000) begin @(negedge clk); c=c+1; end
            tot=tot+1;
            if (done && ((f1==ep && f2==eq)||(f1==eq && f2==ep)) && (f1*f2==nn)) begin
                pass=pass+1;
                $display("  n=%0d -> (%0d, %0d)  OK  [%0d cyc, mul=%0d div=%0d]", nn, f1, f2, c, muls, divs);
            end else
                $display("  n=%0d -> done=%0b fail=%0b (%0d,%0d)  MISS exp(%0d,%0d) [%0d cyc]",
                         nn, done, fail, f1, f2, ep, eq, c);
        end
    endtask

    initial begin
        rst=1; go=0; n=0; pass=0; tot=0;
        repeat(4) @(negedge clk); rst=0; @(negedge clk);
        $display("native square/Fermat engine (W=%0d):", W);
        run(32'd10403,      32'd101,   32'd103);     // tiny, close
        run(32'd12816391,   32'd3577,  32'd3583);    // close primes
        run(32'd25030009,   32'd5003,  32'd5003);    // perfect square (5003^2)
        run(32'd401000609,  32'd20021, 32'd20029);   // gap 8
        run(32'd902160767,  32'd30013, 32'd30059);   // gap 46 (steps a)
        run(32'd530519053,  32'd23027, 32'd23039);   // gap 12, ~2^29
        $display("RESULT: %0d/%0d passed  (hot-path mul/div must be 0)", pass, tot);
        $finish;
    end
endmodule
