`timescale 1ns/1ps
// antipode_mesh -- the paired plates coupled by the ANTIPODAL cross-plate path (= the fold C^15 = -1).
// Both plates run the ordinary tick C. Because -1 is CENTRAL (C(-q) = -C(q)), if the DOWN plate is seeded
// as the antipodal mirror of the UP plate, the two copies stay antipodal partners at EVERY tick with NO
// cross-plate transport -- the coupling is free and exact. This gives memory two things:
//   * FOLD CROSSES PLATES: at t=15 the up plate holds exactly what the down plate held at t=0 (C^15 = -1).
//   * FREE PER-NODE PARITY/ECC: the invariant  up[X] == down[-X]  holds forever; any single-plate fault
//     breaks it (detected). Spend the antipodal pair on 2x capacity OR on this self-checking mirror.
// Seed (identity payload): up plate node m = m ; down plate node m = NEG[m]  (so up[X]==down[-X]).
//   NPAIR pairs => 2*NPAIR plates; 72 plates = 36 up + 36 down => NPAIR=36.
module antipode_mesh_nosub #(parameter int NPAIR=2, parameter int NB=7) (
    input  logic clk, rst, step,
    input  logic fault_en, input logic [$clog2(2*NPAIR)-1:0] fault_pl, input logic [6:0] fault_node,
    input  logic [NB-1:0] fault_val,
    output logic [2*NPAIR*120*NB-1:0] state_o
);
    localparam int NPL = 2*NPAIR, N = NPL*120;
    logic [6:0] Ctick[0:119], Cinv[0:119];
    initial begin $readmemh("rom_tick.hex",Ctick); end
    // ⚑ rom_neg.hex DELETED: it is exactly 119-n (verified 120/120, control 0/120).
    //   The antipode is ONE SUBTRACT -- the labelling already encodes it. 840 bits of ROM saved.
    integer ii; initial for (ii=0; ii<120; ii=ii+1) Cinv[Ctick[ii]] = ii[6:0];

    logic [N*NB-1:0] state;
    assign state_o = state;

    genvar pp, m;
    generate for (pp=0; pp<NPL; pp=pp+1) begin : plate
        for (m=0; m<120; m=m+1) begin : cel
            wire [$clog2(N)-1:0] here = pp*120 + m;
            wire [$clog2(N)-1:0] src  = pp*120 + Cinv[m];         // pull-form tick: value at Cinv[m] -> m
            always_ff @(posedge clk) begin
                if (rst)                                                   // antipodal seed
                    state[here*NB +: NB] <= pp[0] ? (7'd119 - m[6:0]) : m[NB-1:0];  // antipode = 119-m, no ROM
                else if (fault_en && pp==fault_pl && m==fault_node[6:0])
                    state[here*NB +: NB] <= fault_val;                     // corruption (for the ECC demo)
                else if (step)
                    state[here*NB +: NB] <= state[src*NB +: NB];           // both plates run C
            end
        end
    end endgenerate
endmodule
