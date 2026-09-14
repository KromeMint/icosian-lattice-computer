`timescale 1ns/1ps
// parity_mesh -- the 72-plate mesh RE-PAIRED as up/down PARITY MIRRORS (the framework's chiral invitation).
// Plates come in pairs. The UP plate rotates by conjugation-by-g (q->g*q*g^-1); the DOWN plate by the parity
// mirror conjugation-by-g^-1 (q->g^-1*q*g) -- inverse rotations, the two handedness of the same A5 axis.
// Both are magnitude-preserving (rom_conj fixes Re). A pair is a rotation and its mirror sharing one axis;
// they re-coincide only at the fold-like return (g^k = g^-k). This is the P (parity) axis of the mesh,
// orthogonal to the dual ring's T axis (C vs C^-1). Same flat-packed, per-plate generate idiom as the mesh.
//   NPAIR pairs => 2*NPAIR plates; 72 plates = 36 up + 36 down => NPAIR=36 is the target.
module parity_mesh #(parameter int NPAIR=2, parameter int NB=7) (
    input  logic clk, rst, step,
    input  logic [6:0] g,                            // the A5 rotation axis (up uses g, down uses g^-1)
    output logic [2*NPAIR*120*NB-1:0] state_o
);
    localparam int NPL = 2*NPAIR, N = NPL*120;
    logic [6:0] CJ [0:14399], INV [0:119];
    initial begin $readmemh("rom_conj.hex",CJ); $readmemh("rom_inv.hex",INV); end
    wire [6:0] ig = INV[g];

    logic [N*NB-1:0] state;
    assign state_o = state;

    genvar pp, m;
    generate for (pp=0; pp<NPL; pp=pp+1) begin : plate
        for (m=0; m<120; m=m+1) begin : cel
            // UP (even pp): pull for conj_g is CJ[g^-1][m].  DOWN (odd pp): conj_{g^-1} pull is CJ[g][m].
            wire [13:0] cjsrc = pp[0] ? (g*14'd120 + 14'(m)) : (ig*14'd120 + 14'(m));
            wire [$clog2(N)-1:0] here = pp*120 + m;
            wire [$clog2(N)-1:0] src  = pp*120 + CJ[cjsrc];
            always_ff @(posedge clk) begin
                if (rst)        state[here*NB +: NB] <= m[NB-1:0];              // identity seed
                else if (step)  state[here*NB +: NB] <= state[src*NB +: NB];    // rotate (up: conj_g, down: conj_g^-1)
            end
        end
    end endgenerate
endmodule
