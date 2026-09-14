`timescale 1ns/1ps
// Prove the antipodal cross-plate coupling as a MEMORY property:
//   INVARIANT : up[X] == down[-X] holds every tick (free per-node parity, no cross-plate transport).
//   FOLD      : at t=15 the up plate == what the down plate held at t=0 (C^15 = antipode -> plates swap).
//   RECALL    : at t=30 (C^30=I) both plates back to the seed.
//   FAULT     : corrupt one down-plate node -> the invariant breaks (detected).
// pair 0 = plate0 (up) + plate1 (down). NPAIR=2 -> 4 plates, 480 nodes.
module tb_antipode_mesh;
    localparam int NPAIR=2, NB=7;
    logic clk=0; always #5 clk=~clk;
    logic rst, step, fault_en; logic [$clog2(2*NPAIR)-1:0] fault_pl; logic [6:0] fault_node; logic [NB-1:0] fault_val;
    logic [2*NPAIR*120*NB-1:0] st;
    antipode_mesh #(.NPAIR(NPAIR),.NB(NB)) dut (.clk,.rst,.step,.fault_en,.fault_pl,.fault_node,.fault_val,.state_o(st));

    logic [6:0] NEGt[0:119];
    integer m, n, inv_bad, fold_ok, recall_bad, viol;
    function [NB-1:0] up(input integer x);   up = st[(0*120+x)*NB +: NB]; endfunction   // plate0
    function [NB-1:0] dn(input integer x);   dn = st[(1*120+x)*NB +: NB]; endfunction   // plate1
    initial $readmemh("rom_neg.hex", NEGt);

    task check_invariant(output integer bad); begin
        bad=0; for (m=0;m<120;m=m+1) if (up(m) !== dn(NEGt[m])) bad=bad+1; end
    endtask

    initial begin
        rst=1; step=0; fault_en=0; fault_pl=0; fault_node=0; fault_val=0;
        @(negedge clk); @(negedge clk); rst=0; #1;

        // INVARIANT after 7 ticks
        for (n=0;n<7;n=n+1) begin @(negedge clk); step=1; end
        @(negedge clk); step=0; #1;
        check_invariant(inv_bad);
        $display("INVARIANT up[X]==down[-X] after 7 ticks: violations=%0d  -> %s",
                 inv_bad, (inv_bad==0)?"free per-node parity holds":"FAIL");

        // FOLD at t=15: up plate == down's t=0 seed (= NEG[m])
        for (n=7;n<15;n=n+1) begin @(negedge clk); step=1; end
        @(negedge clk); step=0; #1;
        fold_ok=0; for (m=0;m<120;m=m+1) if (up(m)===NEGt[m]) fold_ok=fold_ok+1;
        $display("FOLD at t=15: up-plate == down's t=0 contents in %0d/120 nodes  -> %s",
                 fold_ok, (fold_ok==120)?"the fold swapped the plates (C^15=antipode)":"FAIL");

        // RECALL at t=30
        for (n=15;n<30;n=n+1) begin @(negedge clk); step=1; end
        @(negedge clk); step=0; #1;
        recall_bad=0; for (m=0;m<120;m=m+1) begin
            if (up(m)!==m[NB-1:0]) recall_bad=recall_bad+1;
            if (dn(m)!==NEGt[m])   recall_bad=recall_bad+1;
        end
        $display("RECALL at t=30 (C^30=I): mismatches vs seed = %0d", recall_bad);

        // FAULT: corrupt one down-plate node, invariant must break
        @(negedge clk); step=0; fault_en=1; fault_pl=1; fault_node=7'd5; fault_val=7'd99;
        @(negedge clk); fault_en=0; #1;
        check_invariant(viol);
        $display("FAULT (down node5 corrupted): invariant violations=%0d  -> %s",
                 viol, (viol>0)?"single-plate fault DETECTED":"missed");

        $display("VERDICT: %s -- antipodal cross-plate coupling: free per-node parity, fold swaps plates, recall exact.",
                 (inv_bad==0 && fold_ok==120 && recall_bad==0 && viol>0)?"PASS":"FAIL");
        $finish;
    end
endmodule
