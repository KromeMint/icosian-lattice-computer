`timescale 1ns/1ps
// Verify the FIXED sequential reduction in sieve72_core: count + XOR-checksum must equal the reference
// (wheel-30, primes 2/3/5 only, prime itself exempt) over a small window. Proves the reduction rewrite is
// functionally correct; the cell/strike logic is unchanged from the verified M1.
module tb_sieve72_core;
    localparam int N=240, N0=2;                 // 2 plates worth; window [2,242)
    logic clk=0; always #5 clk=~clk;
    logic rst, go; logic [13:0] count; logic [15:0] chk; logic done;
    logic [7:0] seed [0:N-1];

    // build self-seed ROM: rw = {ex[2]=(n==5), ex[1]=(n==3), ex[0]=(n==2), phi[4:0]=n%30}
    integer j, n; logic [4:0] ph;
    initial for (j=0;j<N;j=j+1) begin
        n=N0+j; ph=(n%30); seed[j] = { (n==5), (n==3), (n==2), ph };
    end

    sieve72_core #(.N(N)) dut (.clk,.rst,.go,.seedrom(seed),.count,.chk,.done);

    // reference
    function automatic bit exp_mark(input int m);
        exp_mark = ((m%2==0)&&(m!=2)) || ((m%3==0)&&(m!=3)) || ((m%5==0)&&(m!=5));
    endfunction
    integer i; logic [13:0] ref_count; logic [15:0] ref_chk;
    initial begin
        ref_count=0; ref_chk=0;
        for (i=0;i<N;i=i+1) if (!exp_mark(N0+i)) begin ref_count=ref_count+1; ref_chk=ref_chk ^ i[15:0]; end
        rst=0; go=0;                         // SILICON CONDITION: never assert reset; rely on power-up load one-shot
        repeat(6) @(negedge clk);            // let the power-up load fire + settle
        @(negedge clk); go=1; @(negedge clk); go=0;
        wait(done); @(negedge clk); #1;
        $display("sieve72_core FIX check  window [%0d,%0d) N=%0d", N0, N0+N, N);
        $display("  count  RTL=%0d  ref=%0d  %s", count, ref_count, (count===ref_count)?"OK":"MISMATCH");
        $display("  chk    RTL=0x%04h ref=0x%04h  %s", chk, ref_chk, (chk===ref_chk)?"OK":"MISMATCH");
        $display("  RESULT: %s", (count===ref_count && chk===ref_chk)?"PASS (sequential reduction == reference)":"FAIL");
        $finish;
    end
endmodule
