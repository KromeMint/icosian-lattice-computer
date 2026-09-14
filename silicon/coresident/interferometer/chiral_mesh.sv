`timescale 1ns/1ps
// chiral_mesh -- NP plates of the chiral store, replicated (the scale-out unit). Each plate is 120 nodes
// carrying an NB-bit carrier word; a global LEFT step (q->gL*q) and RIGHT step (q->q*gR) advance EVERY
// plate's store in lock-step from the shared Z[phi] multiply tables. Plates are independent (no cross-plate
// wiring in the transport) -- replication is linear in NP. Same packing idiom as consensus_top (flat state,
// per-plate generate). Transport only: the golden-alphabet self-cert is a spot unit (magnitude_cpu), not
// replicated per node -- exactly how the dual ring scales the rings without per-node magnitude.
//   72 plates (36 up + 36 down) = 8,640 nodes is the target; verilate a small NP to prove the replication.
module chiral_mesh #(parameter int NP=4, parameter int NB=7) (
    input  logic clk, rst,
    input  logic step_l, step_r,
    input  logic [6:0] gL, gR,                       // selected left/right generators (default G5=1,G6=87)
    input  logic we, input logic [$clog2(NP)-1:0] wp, input logic [6:0] wnode, input logic [NB-1:0] wval,
    output logic [NP*120*NB-1:0] state_o
);
    localparam int N = NP*120;
    logic [6:0] LM [0:14399], RM [0:14399], INV [0:119];
    initial begin $readmemh("rom_leftmul.hex",LM); $readmemh("rom_rightmul.hex",RM); $readmemh("rom_inv.hex",INV); end
    wire [6:0] igL = INV[gL], igR = INV[gR];

    logic [N*NB-1:0] state;
    assign state_o = state;

    genvar gp, gm;
    generate for (gp=0; gp<NP; gp=gp+1) begin : plate
        for (gm=0; gm<120; gm=gm+1) begin : cel
            wire [13:0] lsrc = igL*14'd120 + 14'(gm);   // node index gL^-1 * gm  (left pull-source)
            wire [13:0] rsrc = igR*14'd120 + 14'(gm);   // node index gm * gR^-1  (right pull-source)
            wire [$clog2(N)-1:0] here = gp*120 + gm;
            wire [$clog2(N)-1:0] lsn  = gp*120 + LM[lsrc];
            wire [$clog2(N)-1:0] rsn  = gp*120 + RM[rsrc];
            always_ff @(posedge clk) begin
                if (rst)                                  state[here*NB +: NB] <= gm[NB-1:0];   // identity seed
                else if (we && wp==gp[$clog2(NP)-1:0] && wnode==gm[6:0])
                                                          state[here*NB +: NB] <= wval;
                else if (step_l)                          state[here*NB +: NB] <= state[lsn*NB +: NB];
                else if (step_r)                          state[here*NB +: NB] <= state[rsn*NB +: NB];
            end
        end
    end endgenerate
endmodule
