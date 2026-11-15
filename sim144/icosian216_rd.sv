`default_nettype none
// 216 plates = 36 x scaled_perm_coupled_rd(NP=6). READOUT VARIANT.
// No load path in fabric (FF INIT seeding); no XOR fold; a real indexed readout.
// Addressing is flat: {sel[5:0] cell, rd_plate[2:0], rd_node[6:0]} -> one 7-bit label.
// SELFCHK is enabled on CELL 0 ONLY: 840 shadow FF + comparator is cheap for one cell and
// the other 35 are the same netlist with a different seed, so one functional witness plus
// the full readout sweep (which proves all 36 seeds distinct) covers the array.
module icosian216_rd #(parameter int NB=7, parameter int NCELL=36) (
    input  var logic clk, input var logic enable,
    input  var logic [5:0] sel, input var logic [2:0] rd_plate, input var logic [6:0] rd_node,
    input  var logic cap,
    output var logic [NB-1:0] rd_q,
    output var logic eq, output var logic nz);
    logic [NCELL-1:0][NB-1:0] cq;
    logic [NCELL-1:0]         ce, cn;
    genvar c;
    generate for (c=0;c<NCELL;c++) begin : u_cell
        scaled_perm_coupled_rd #(.NP(6), .NB(NB), .CID(c), .SELFCHK(c==0)) u (
            .clk(clk), .enable(enable), .rd_plate(rd_plate), .rd_node(rd_node),
            .rd_q(cq[c]), .cap(cap), .eq(ce[c]), .nz(cn[c]));
    end endgenerate
    logic [NB-1:0] q1;
    always_ff @(posedge clk) q1 <= cq[sel];
    assign rd_q = q1;
    always_ff @(posedge clk) begin eq <= ce[0]; nz <= cn[0]; end
endmodule
`default_nettype wire
