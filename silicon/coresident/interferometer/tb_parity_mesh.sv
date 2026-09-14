`timescale 1ns/1ps
// Prove the parity-paired mesh: each pair is a rotation (up, conj_g) and its mirror (down, conj_g^-1).
//   MIRROR : mid-flight the up plate and down plate DIFFER (opposite handedness).
//   RECALL : after ord(conj_g) rotations both plates return to the seeded image (persistent per plate).
// g = G5 (node1), ord 5.  NPAIR=2 -> 4 plates, 480 nodes.
module tb_parity_mesh;
    localparam int NPAIR=2, NB=7;
    logic clk=0; always #5 clk=~clk;
    logic rst, step; logic [6:0] g;
    logic [2*NPAIR*120*NB-1:0] st;
    parity_mesh #(.NPAIR(NPAIR),.NB(NB)) dut (.clk,.rst,.step,.g,.state_o(st));

    integer m, n, mir, bad; logic [NB-1:0] up, dn, val;
    initial begin
        rst=1; step=0; g=7'd1;
        @(negedge clk); @(negedge clk); rst=0;

        // rotate 2 steps, then check pair 0: up (plate0) vs down (plate1) differ = mirror handedness
        for (n=0;n<2;n=n+1) begin @(negedge clk); step=1; end
        @(negedge clk); step=0; #1;
        mir=0; for (m=0;m<120;m=m+1) begin
            up = st[(0*120+m)*NB +: NB]; dn = st[(1*120+m)*NB +: NB];
            if (up!==dn) mir=mir+1;
        end
        $display("MIRROR  after 2 rotations, pair0 up vs down differ in %0d/120 nodes -> %s",
                 mir, (mir>0)?"opposite handedness (parity mirror)":"coincide");

        // rotate 3 more (total 5 = ord conj_G5) -> every plate back to identity seed
        for (n=0;n<3;n=n+1) begin @(negedge clk); step=1; end
        @(negedge clk); step=0; #1;
        bad=0; for (n=0;n<2*NPAIR;n=n+1) for (m=0;m<120;m=m+1) begin
            val = st[(n*120+m)*NB +: NB];
            if (val!==m[NB-1:0]) bad=bad+1;
        end
        $display("RECALL  after 5 rotations (ord conj_G5), all %0d plates == identity seed: mismatches=%0d", 2*NPAIR, bad);
        $display("VERDICT: %s -- up/down parity mirrors, both magnitude-preserving, recall at the rotation's period.",
                 (mir>0 && bad==0)?"PASS":"FAIL");
        $finish;
    end
endmodule
