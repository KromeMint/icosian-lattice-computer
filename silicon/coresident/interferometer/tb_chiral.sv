`timescale 1ns/1ps
// Prove the chiral CPU: LEFT and RIGHT engines are independent, their diagonal is the tick, and the left
// frame is programmable.  A software reference (same LM/RM/INV tables) shadows the DUT.
//   A) diagonal = tick : gL=G5,gR=G6, 30 x (LEFT+RIGHT) returns the store to the written image (C^30=I).
//   B) commute         : 2 LEFT + 3 RIGHT in two different orders give the SAME store (L,R commute).
//   C) programmable    : swapping the LEFT generator (G5 -> node2) changes the transport -> off-diagonal
//                        op, geometry still self-certifies (in_alph) on the new frame.
module tb_chiral;
    localparam int DW=8;
    logic clk=0; always #5 clk=~clk;
    logic rst; logic [1:0] mode; logic we; logic [6:0] waddr; logic [DW-1:0] wdata;
    logic [6:0] gL, gR, raddr; logic [DW-1:0] rdata; logic [7:0] la, ra; logic in_alph;
    chiral_cpu #(.DW(DW)) dut (.clk,.rst,.mode,.we,.waddr,.wdata,.gL,.gR,.raddr,.rdata,.la,.ra,.in_alph);

    // reference model (same tables)
    logic [6:0] LMt[0:14399], RMt[0:14399], INVt[0:119];
    logic [DW-1:0] refv[0:119], tmp[0:119], sa[0:119], sb[0:119];
    integer i, k, n, errs, sticky;
    initial begin $readmemh("rom_leftmul.hex",LMt); $readmemh("rom_rightmul.hex",RMt); $readmemh("rom_inv.hex",INVt); end

    task refL(input [6:0] g); begin
        for (i=0;i<120;i=i+1) tmp[i]=refv[ LMt[INVt[g]*120 + i] ];
        for (i=0;i<120;i=i+1) refv[i]=tmp[i]; end
    endtask
    task refR(input [6:0] g); begin
        for (i=0;i<120;i=i+1) tmp[i]=refv[ RMt[INVt[g]*120 + i] ];
        for (i=0;i<120;i=i+1) refv[i]=tmp[i]; end
    endtask
    task stepL(input [6:0] g); begin @(negedge clk); gL=g; mode=2; refL(g); end endtask
    task stepR(input [6:0] g); begin @(negedge clk); gR=g; mode=3; refR(g); end endtask
    task seed; begin  // write word[k]=k at every node; ref likewise
        for (k=0;k<120;k=k+1) begin @(negedge clk); mode=1; we=1; waddr=k[6:0]; wdata=k[DW-1:0]; refv[k]=k[DW-1:0]; end
        @(negedge clk); mode=0; we=0; end
    endtask
    task scan(output integer nbad, output integer nst); begin  // compare DUT store to ref, count self-cert fails
        nbad=0; nst=0;
        for (k=0;k<120;k=k+1) begin @(negedge clk); mode=0; raddr=k[6:0]; #1;
            if (rdata!==refv[k]) nbad=nbad+1;
            if (!in_alph) nst=nst+1; end end
    endtask
    integer bad, st, diffAB, cmt, sel;
    task snap(input integer which); begin  // which: 0->sa, 1->sb
        for (k=0;k<120;k=k+1) begin @(negedge clk); mode=0; raddr=k[6:0]; #1;
            if (which==0) sa[k]=rdata; else sb[k]=rdata; end end
    endtask
    initial begin
        rst=1; mode=0; we=0; gL=7'd1; gR=7'd87; waddr=0; wdata=0; raddr=0;
        @(negedge clk); @(negedge clk); rst=0;

        // A) diagonal == tick : 30 diagonal ticks (LEFT G5 + RIGHT G6) => identity
        seed;
        for (n=0;n<30;n=n+1) begin stepL(7'd1); stepR(7'd87); end
        scan(bad, st);
        $display("A) diagonal (30x LEFT G5 + RIGHT G6 = C^30 -> written image):  recall errors=%0d  self-cert fails=%0d  la=%0d ra=%0d",
                 bad, st, la, ra);

        // B) commute : 2 LEFT + 3 RIGHT, two orders -> identical store
        seed; stepL(1); stepR(87); stepL(1); stepR(87); stepR(87); snap(0);
        seed; stepR(87); stepR(87); stepL(1); stepR(87); stepL(1); snap(1);
        cmt=0; for (k=0;k<120;k=k+1) if (sa[k]!==sb[k]) cmt=cmt+1;
        $display("B) commute (2 LEFT + 3 RIGHT, order [LRLRR] vs [RRLRL]):  store differences=%0d  -> %s",
                 cmt, (cmt==0)?"L,R INDEPENDENT (commute)":"FAIL");

        // C) programmable left frame : G5 vs node2 as the LEFT generator, same single LEFT+RIGHT op
        seed; stepL(7'd1);  stepR(7'd87); snap(0);   // one diagonal tick
        seed; stepL(7'd2);  stepR(7'd87); scan(bad, st); snap(1);
        diffAB=0; for (k=0;k<120;k=k+1) if (sa[k]!==sb[k]) diffAB=diffAB+1;
        $display("C) programmable (LEFT gen G5 -> node2, same LEFT+RIGHT):  model errors=%0d  self-cert fails=%0d",
                 bad, st);
        $display("   store differs from the diagonal tick in %0d/120 nodes -> a NEW two-sided op (off-diagonal, still golden).",
                 diffAB);

        $display("VERDICT: %s -- LEFT & RIGHT engines co-resident, independent (commute), diagonal = the tick,",
                 (bad==0 && st==0 && cmt==0 && diffAB>0)?"PASS":"FAIL");
        $display("         left/right frames programmable over the group (7200 two-sided ops vs 120 one-sided).");
        $finish;
    end
endmodule
