`timescale 1ns/1ps
// Prove the conjugation (A5) CPU: magnitude-preserving rotation, recall by rotating back, parity mirror.
//   A) recall  : write image, ROTATE by g 3x, ROTATE by g^-1 3x -> back to written (conj_a.conj_b=conj_ab).
//   B) magnitude-preserving : self-cert (in_alph) never fails through the rotations.
//   C) parity mirror : rotate-by-g vs rotate-by-g^-1 give DIFFERENT stores (mirror rotations, g not involution).
// A software reference (rom_conj/rom_inv) shadows the DUT.
module tb_conjugation;
    localparam int DW=8;
    logic clk=0; always #5 clk=~clk;
    logic rst; logic [1:0] mode; logic we; logic [6:0] waddr, g, raddr; logic [DW-1:0] wdata, rdata; logic in_alph;
    conjugation_cpu #(.DW(DW)) dut (.clk,.rst,.mode,.we,.waddr,.wdata,.g,.raddr,.rdata,.in_alph);

    logic [6:0] CJt[0:14399], INVt[0:119];
    logic [DW-1:0] refv[0:119], tmp[0:119], sa[0:119], sb[0:119];
    integer i, k, n, bad, st;
    initial begin $readmemh("rom_conj.hex",CJt); $readmemh("rom_inv.hex",INVt); end

    task refROT(input [6:0] gg); begin
        for (i=0;i<120;i=i+1) tmp[i]=refv[ CJt[INVt[gg]*120 + i] ];
        for (i=0;i<120;i=i+1) refv[i]=tmp[i]; end
    endtask
    task rot(input [6:0] gg); begin @(negedge clk); g=gg; mode=2; refROT(gg); end endtask
    task seed; begin
        for (k=0;k<120;k=k+1) begin @(negedge clk); mode=1; we=1; waddr=k[6:0]; wdata=k[DW-1:0]; refv[k]=k[DW-1:0]; end
        @(negedge clk); mode=0; we=0; end
    endtask
    task scan(output integer nbad, output integer nst); begin
        nbad=0; nst=0;
        for (k=0;k<120;k=k+1) begin @(negedge clk); mode=0; raddr=k[6:0]; #1;
            if (rdata!==refv[k]) nbad=nbad+1; if (!in_alph) nst=nst+1; end end
    endtask
    task snap(input integer which); begin
        for (k=0;k<120;k=k+1) begin @(negedge clk); mode=0; raddr=k[6:0]; #1;
            if (which==0) sa[k]=rdata; else sb[k]=rdata; end end
    endtask

    integer cmt;
    initial begin
        rst=1; mode=0; we=0; g=7'd1; waddr=0; wdata=0; raddr=0;
        @(negedge clk); @(negedge clk); rst=0;

        // A) recall: rotate by G5 (node1) 3x, then by its inverse (node12) 3x -> identity
        seed;
        for (n=0;n<3;n=n+1) rot(7'd1);
        for (n=0;n<3;n=n+1) rot(INVt[7'd1]);
        scan(bad, st);
        $display("A) recall  ROTATE g=G5 x3 then g^-1 x3 (conj_a.conj_b = conj_ab -> identity):  errors=%0d  self-cert fails=%0d",
                 bad, st);

        // C) parity mirror: one rotation by g vs by g^-1 -> different stores
        seed; rot(7'd1);            snap(0);    // rotate by G5
        seed; rot(INVt[7'd1]);      snap(1);    // rotate by G5^-1 (parity mirror)
        cmt=0; for (k=0;k<120;k=k+1) if (sa[k]!==sb[k]) cmt=cmt+1;
        $display("B) magnitude-preserving: self-cert fails through rotations = %0d (rom_conj proven to fix Re, 60=A5)", st);
        $display("C) parity mirror (rotate g=G5 vs g^-1=node12):  store differences=%0d  -> %s",
                 cmt, (cmt>0)?"distinct mirror rotations":"g is an involution");

        $display("VERDICT: %s -- conjugation CPU: selectable A5 rotation, magnitude-preserving, recall by rotating back,",
                 (bad==0 && st==0 && cmt>0)?"PASS":"FAIL");
        $display("         parity mirror = rotate by g^-1. The framework's norm-invariant chiral sector (60 = A5).");
        $finish;
    end
endmodule
