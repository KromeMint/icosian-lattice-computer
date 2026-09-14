`timescale 1ns/1ps
// Demonstrate select_cpu capacity = 120 (angular) x N_s (radial pages). Write a unique constant to every
// (bank, cel, s) location, read all back, confirm 120*N_s independent addressable cells + self-cert.
module tb_select;
    localparam int RB=3, NS=(1<<RB), CAP=120*NS, W=16;
    logic clk=0; always #5 clk=~clk;
    logic we; logic [1:0] bank; logic [4:0] cel; logic [RB-1:0] s_in; logic [3:0] lag; logic [W-1:0] dp;
    logic [6:0] node; logic [W-1:0] ko; logic [RB-1:0] so; logic [2:0] mag; logic in_alph;
    select_cpu #(.W(W), .RB(RB)) dut (.clk,.we,.bank,.cel,.s_in,.lag,.delta_perm(dp),
                                      .node,.konst_out(ko),.s_out(so),.mag,.in_alph);
    integer b,c,s,errs,i,sticky,ncov; integer seen [0:CAP-1];
    function automatic int tag(input int bb,input int cc,input int ss); return ((bb*30+cc)*NS+ss); endfunction
    initial begin
        lag=4'd1; errs=0; sticky=0;
        // WRITE every (bank,cel,radial-page) with a unique constant
        for (b=0;b<4;b++) for (c=0;c<30;c++) for (s=0;s<NS;s++) begin
            @(negedge clk); bank=b[1:0]; cel=c[4:0]; s_in=s[RB-1:0]; dp=tag(b,c,s); we=1;
            @(negedge clk); we=0;
        end
        // READ-BACK all locations; verify value + coverage + self-cert
        for (i=0;i<CAP;i++) seen[i]=0;
        for (b=0;b<4;b++) for (c=0;c<30;c++) for (s=0;s<NS;s++) begin
            @(negedge clk); bank=b[1:0]; cel=c[4:0]; s_in=s[RB-1:0]; lag=4'd1; #1;
            if (ko !== tag(b,c,s)) errs=errs+1;
            seen[node*NS + s] = seen[node*NS + s] + 1;
            if (!in_alph) sticky=sticky+1;
        end
        ncov=0; for (i=0;i<CAP;i++) if (seen[i]==1) ncov=ncov+1;
        $display("select_cpu capacity test (RB=%0d -> N_s=%0d):", RB, NS);
        $display("  addressable locations covered = %0d / %0d   (= 120 angular x %0d radial pages)", ncov, CAP, NS);
        $display("  per-location read-back errors = %0d", errs);
        $display("  magnitude self-cert over sweep = %s", (sticky==0)?"OK":"FAIL");
        $display("  VERDICT: %s -- capacity = 120 x N_s = %0d cells (N_s bounded by stably-distinguishable radial scales)",
                 (errs==0 && ncov==CAP && sticky==0)?"PASS":"FAIL", CAP);
        $finish;
    end
endmodule
