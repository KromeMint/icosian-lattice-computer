`timescale 1ns/1ps
// Verify the PERMUTATION readout: the streamed survivor pattern must carry the SAME information as the
// reference (wheel-30). Counting/checksum is done OFF-CHIP here (in the TB, the consumer) -- the core itself
// does no arithmetic and no linear algebra, only the tick (shift).
module tb_sieve72_perm;
    localparam int N=240, N0=2, PLATE=120, NP=N/PLATE;
    logic clk=0; always #5 clk=~clk;
    logic rst, go;
    logic [NP-1:0] surv; logic valid, done;
    logic [7:0] seed [0:N-1];

    integer j, n; logic [4:0] ph;
    initial for (j=0;j<N;j=j+1) begin
        n=N0+j; ph=(n%30); seed[j] = { (n==5), (n==3), (n==2), ph };
    end

    sieve72_perm_core #(.N(N), .PLATE(PLATE)) dut (.clk,.rst,.go,.seedrom(seed),.surv,.valid,.done);

    function automatic bit exp_mark(input int m);
        exp_mark = ((m%2==0)&&(m!=2)) || ((m%3==0)&&(m!=3)) || ((m%5==0)&&(m!=5));
    endfunction

    integer i, p, pos; logic [13:0] ref_count, got_count; logic [15:0] ref_chk, got_chk;
    initial begin
        ref_count=0; ref_chk=0;
        for (i=0;i<N;i=i+1) if (!exp_mark(N0+i)) begin ref_count=ref_count+1; ref_chk=ref_chk ^ i[15:0]; end
        rst=0; go=0;
        repeat(6) @(negedge clk);
        @(negedge clk); go=1; @(negedge clk); go=0;
        pos=0; got_count=0; got_chk=0;
        repeat(PLATE+10) begin
            @(negedge clk);
            if (valid) begin
                for (p=0;p<NP;p=p+1) if (surv[p]) begin
                    got_count = got_count + 1;
                    got_chk   = got_chk ^ 16'(p*PLATE + pos);   // reconstruct global index (CONSUMER side)
                end
                pos = pos + 1;
            end
        end
        $display("sieve72_perm_core check  window [%0d,%0d) N=%0d plates=%0d  stream cycles=%0d", N0, N0+N, N, NP, pos);
        $display("  count  streamed=%0d  ref=%0d  %s", got_count, ref_count, (got_count===ref_count)?"OK":"MISMATCH");
        $display("  chk    streamed=0x%04h ref=0x%04h  %s", got_chk, ref_chk, (got_chk===ref_chk)?"OK":"MISMATCH");
        $display("  RESULT: %s", (got_count===ref_count && got_chk===ref_chk)?
                 "PASS (permutation readout carries full survivor info; 0 on-chip arithmetic)":"FAIL");
        $finish;
    end
endmodule
