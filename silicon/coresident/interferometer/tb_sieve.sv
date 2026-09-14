`timescale 1ns/1ps
// M1 testbench: seed candidates [N0, N0+NCAND), pulse SIEVE, and check the RTL mark lane bit-for-bit against
// the sieve_ref rule (strike p iff n%p==0 and n!=p, for p in {2,3,5,7,11,13}). Then TICK once and confirm
// every phase advanced to (n+1) mod 30 (the recurrence). NCAND=120 -> candidates [2,122).
module tb_sieve;
    localparam int NCAND=120, N0=2;
    logic clk=0; always #5 clk=~clk;
    logic rst, tick, sieve, seed_en; logic [6:0] seed_addr, raddr;
    logic [4:0] seed_phi; logic [2:0] seed_c7; logic [3:0] seed_c11, seed_c13; logic [12:0] seed_n;
    logic [4:0] phi_o; logic mark_o;
    sieve_top #(.NCAND(NCAND)) dut (.clk,.rst,.tick,.sieve,.seed_en,.seed_addr,.seed_phi,.seed_c7,.seed_c11,
                                    .seed_c13,.seed_n,.raddr,.phi_o,.mark_o);

    function automatic bit exp_mark(input int n);
        exp_mark = 1'b0;
        if (n%2==0 && n!=2)  exp_mark=1'b1;
        if (n%3==0 && n!=3)  exp_mark=1'b1;
        if (n%5==0 && n!=5)  exp_mark=1'b1;
        if (n%7==0 && n!=7)  exp_mark=1'b1;
        if (n%11==0 && n!=11) exp_mark=1'b1;
        if (n%13==0 && n!=13) exp_mark=1'b1;
    endfunction

    integer g, n, bad_mark, bad_rec, surv;
    initial begin
        rst=1; tick=0; sieve=0; seed_en=0; seed_addr=0; raddr=0;
        seed_phi=0; seed_c7=0; seed_c11=0; seed_c13=0; seed_n=0;
        @(negedge clk); @(negedge clk); rst=0;

        // seed candidates
        for (g=0; g<NCAND; g=g+1) begin
            n = N0+g; @(negedge clk);
            seed_en=1; seed_addr=g[6:0]; seed_phi=(n%30); seed_c7=(n%7); seed_c11=(n%11); seed_c13=(n%13); seed_n=n[12:0];
        end
        @(negedge clk); seed_en=0;

        // one SIEVE pulse
        @(negedge clk); sieve=1;
        @(negedge clk); sieve=0;

        // check marks vs the reference rule + count survivors
        bad_mark=0; surv=0;
        for (g=0; g<NCAND; g=g+1) begin
            n=N0+g; @(negedge clk); raddr=g[6:0]; #1;
            if (mark_o !== exp_mark(n)) bad_mark=bad_mark+1;
            if (mark_o==1'b0) surv=surv+1;
        end
        $display("M1 SIEVE  candidates [%0d,%0d): mark-lane mismatches vs reference = %0d; survivors (unmarked) = %0d",
                 N0, N0+NCAND, bad_mark, surv);

        // recurrence: TICK once, every phase must be (n+1) mod 30
        @(negedge clk); tick=1;
        @(negedge clk); tick=0;
        bad_rec=0;
        for (g=0; g<NCAND; g=g+1) begin
            n=N0+g; @(negedge clk); raddr=g[6:0]; #1;
            if (phi_o !== ((n+1)%30)) bad_rec=bad_rec+1;
        end
        $display("M1 RECURRENCE  after one TICK, phase == (n+1) mod 30 for all cells: mismatches = %0d", bad_rec);

        $display("VERDICT: %s -- RTL sieve mark lane matches the reference bit-for-bit; the tick is the residue recurrence.",
                 (bad_mark==0 && bad_rec==0)?"PASS":"FAIL");
        $finish;
    end
endmodule
