`timescale 1ns/1ps
// Replicate the chiral store across NP plates and prove each plate persists+recalls independently.
// Seed identity (node m holds m) on every plate, write a distinct marker at node0 of each plate, run
// 30 diagonal ticks (LEFT G5 + RIGHT G6 = C^30 = I), then recall: node0 == its marker, every other
// node == its id, on ALL plates. Replication is linear in NP (no cross-plate transport wiring).
module tb_chiral_mesh;
    localparam int NP=4, NB=7;
    logic clk=0; always #5 clk=~clk;
    logic rst, step_l, step_r, we; logic [6:0] gL, gR, wnode; logic [$clog2(NP)-1:0] wp; logic [NB-1:0] wval;
    logic [NP*120*NB-1:0] st;
    chiral_mesh #(.NP(NP),.NB(NB)) dut (.clk,.rst,.step_l,.step_r,.gL,.gR,.we,.wp,.wnode,.wval,.state_o(st));

    integer p, m, n, bad; logic [NB-1:0] got, exp;
    initial begin
        rst=1; step_l=0; step_r=0; we=0; gL=7'd1; gR=7'd87; wp=0; wnode=0; wval=0;
        @(negedge clk); @(negedge clk); rst=0;
        // write a distinct marker at node0 of each plate
        for (p=0;p<NP;p=p+1) begin @(negedge clk); we=1; wp=p[$clog2(NP)-1:0]; wnode=7'd0; wval=(7'd100+p[NB-1:0]); end
        @(negedge clk); we=0;
        // 30 diagonal ticks
        for (n=0;n<30;n=n+1) begin
            @(negedge clk); step_l=1; step_r=0;
            @(negedge clk); step_l=0; step_r=1;
        end
        @(negedge clk); step_r=0; #1;
        // recall + verify on every plate
        bad=0;
        for (p=0;p<NP;p=p+1) for (m=0;m<120;m=m+1) begin
            got = st[(p*120+m)*NB +: NB];
            exp = (m==0) ? (7'd100+p[NB-1:0]) : m[NB-1:0];
            if (got!==exp) bad=bad+1;
        end
        $display("chiral_mesh NP=%0d (%0d nodes): seed identity + per-plate marker, 30 diagonal ticks (C^30=I), recall.",
                 NP, NP*120);
        $display("  mismatches across all plates = %0d", bad);
        $display("  VERDICT: %s -- chiral store replicates per plate, independent, persistent, recallable.",
                 (bad==0)?"PASS":"FAIL");
        $finish;
    end
endmodule
