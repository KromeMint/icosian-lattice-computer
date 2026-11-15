`timescale 1ns/1ps
// M3 -- end-to-end RTL sieve at scale (NCAND=480 = 4 plates), checked against a ground-truth primality
// oracle (not just the reference rule): seed the window, one SIEVE pulse, read the survivor (unmarked) set,
// then confirm (a) NO prime was struck (zero false negatives) and (b) the survivors that pass the off-machine
// exact test are EXACTLY the primes in the window. Window [2, 482).
module tb_sieve_scale216;
    localparam int NCAND=25920, N0=2;   // 216 PLATES (capacity mode). Was 480 = 4 plates.
    logic clk=0; always #5 clk=~clk;
    logic rst, tick, sieve; logic [8:0] seed_addr, raddr;
    logic [4:0] seed_phi; logic [2:0] seed_c7; logic [3:0] seed_c11, seed_c13; logic [12:0] seed_n;
    logic [4:0] phi_o; logic mark_o;
    sieve_top #(.NCAND(NCAND)) dut (.clk,.rst,.tick,.sieve,.seed_en(seed_en),.seed_addr,.seed_phi,.seed_c7,
                                    .seed_c11,.seed_c13,.seed_n,.raddr,.phi_o,.mark_o);
    logic seed_en;

    function automatic bit isprime(input int n);
        int i; isprime = (n>=2); i=2;
        while (i*i<=n) begin if (n%i==0) begin isprime=1'b0; i=n; end i=i+1; end
    endfunction

    integer g, n, struck, surv, false_neg, primes, surv_primes;
    initial begin
        rst=1; tick=0; sieve=0; seed_en=0; seed_addr=0; raddr=0;
        seed_phi=0; seed_c7=0; seed_c11=0; seed_c13=0; seed_n=0;
        @(negedge clk); @(negedge clk); rst=0;

        for (g=0; g<NCAND; g=g+1) begin
            n=N0+g; @(negedge clk); seed_en=1; seed_addr=g[8:0];
            seed_phi=(n%30); seed_c7=(n%7); seed_c11=(n%11); seed_c13=(n%13); seed_n=n[12:0];
        end
        @(negedge clk); seed_en=0;
        @(negedge clk); sieve=1; @(negedge clk); sieve=0;

        surv=0; false_neg=0; primes=0; surv_primes=0;
        for (g=0; g<NCAND; g=g+1) begin
            n=N0+g; @(negedge clk); raddr=g[8:0]; #1;
            if (isprime(n)) primes=primes+1;
            if (mark_o==1'b0) begin
                surv=surv+1;
                if (isprime(n)) surv_primes=surv_primes+1;   // survivor that is actually prime
            end else if (isprime(n)) false_neg=false_neg+1;  // a prime wrongly struck
        end
        $display("M3 SCALE  window [%0d,%0d) = %0d candidates (RTL, %0d plates)", N0, N0+NCAND, NCAND, NCAND/120);
        $display("   survivors=%0d  ground-truth primes=%0d  survivors-that-are-prime=%0d  false negatives=%0d",
                 surv, primes, surv_primes, false_neg);
        $display("VERDICT: %s -- RTL sieve at scale: zero false negatives, and the off-machine test on survivors recovers every prime.",
                 (false_neg==0 && surv_primes==primes)?"PASS":"FAIL");
        $finish;
    end
endmodule
