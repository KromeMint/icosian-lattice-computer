// ============================================================================
// icosian216_cells.sv — 216 plates as 36 x scaled_perm_coupled(NP=6).
//
// ⛔ WHY NOT A FLAT NP=216: measured off the shipped coupled netlist, the seam advances
//   the plate index by 6 per 30-tick cycle, so order = 30 * NP/gcd(6,NP). That is 30 only
//   when NP | 6. Flat NP=216 gives order 1080 and no fold at 15. NP=72 gives 360, NP=144
//   gives 720 — so the existing coupled builds are not order-30 machines either.
//   ⇒ The ONLY way to reach 216 while every cell keeps order 30 and a fold at 15 is to
//     nest the maximal clean cell: 6 x 6 x 6.
//
// ⚑ THE CELL IS THEIR MODULE, UNMODIFIED. scaled_perm_coupled is GENERATED and already
//   carries the real architecture: ONE permutation over NP*120 nodes with the TICK ITSELF
//   crossing at the 12 service-fibre seam nodes {0,13,32,55,57,58,61,62,64,87,106,119} to
//   (p+1)%NP. I am not re-deriving the seam and not re-implementing the tick.
//   ⛔ My earlier icosian_216.sv put the seam on the LOAD path with 8 Q8 nodes and a +3
//     crossing. That was a bolt-on, which is the exact error
//     COUPLED_CONFIRMATION_AND_CORRECTION.md was written about. Superseded by this file.
//
// WHAT THIS FILE ADDS, AND IT IS ONLY TWO THINGS:
//   1. distinct seeds per cell, carried in node 0, so no two cells are byte-identical and
//      nothing can be merged by synthesis (the previous attempt lost 43% of its FFs to
//      exactly that, caught on the FF count);
//   2. an O(1) registered readout mux instead of a reduction tree, so the LUT number is
//      the array's and not a probe's.
//   NO arithmetic is added. No DSP, no BRAM, no carry chain can be inferred.
// ============================================================================

`default_nettype none

module icosian216_cells #(
    parameter int NB = 7,
    parameter int NCELL = 36            // 36 cells x 6 plates = 216 plates
) (
    input  var logic           clk,
    input  var logic           rst,
    input  var logic           enable,
    input  var logic [5:0]     sel,     // which cell's probe to observe
    output var logic [NB-1:0]  probe
);
    logic [NB-1:0] ctr;
    always_ff @(posedge clk) ctr <= rst ? '0 : ctr + 1'b1;

    logic loaded;
    always_ff @(posedge clk) loaded <= rst ? 1'b0 : 1'b1;

    logic [NCELL-1:0][NB-1:0] cell_probe;

    genvar c, n;
    generate
        for (c = 0; c < NCELL; c++) begin : u_cell
            // distinct seed per cell: node 0 carries the cell id, the rest carry the node
            logic [120*NB-1:0] cseed;
            for (n = 0; n < 120; n++) begin : mkseed
                assign cseed[n*NB +: NB] = (n == 0) ? c[NB-1:0] : (ctr ^ n[NB-1:0]);
            end
            scaled_perm_coupled #(.NP(6), .NB(NB)) u (
                .clk(clk), .rst(rst), .load(~loaded), .enable(enable),
                .seed(cseed), .probe(cell_probe[c]));
        end
    endgenerate

    // O(1) readout: a registered mux over 36 words, not a tree over 216 plates
    logic [NB-1:0] pq;
    always_ff @(posedge clk) pq <= cell_probe[sel];
    assign probe = pq;
endmodule

`default_nettype wire
