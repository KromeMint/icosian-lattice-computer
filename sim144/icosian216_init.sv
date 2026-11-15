`default_nettype none
// 216 plates = 36 x scaled_perm_coupled_init(NP=6). No load path in fabric.
module icosian216_init #(parameter int NB=7, parameter int NCELL=36) (
    input  var logic clk, input var logic enable, input var logic [5:0] sel,
    output var logic [NB-1:0] probe);
    logic [NCELL-1:0][NB-1:0] cp;
    genvar c;
    generate for (c=0;c<NCELL;c++) begin : u_cell
        scaled_perm_coupled_init #(.NP(6), .NB(NB), .CID(c)) u (
            .clk(clk), .enable(enable), .probe(cp[c]));
    end endgenerate
    logic [NB-1:0] pq;
    always_ff @(posedge clk) pq <= cp[sel];
    assign probe = pq;
endmodule
`default_nettype wire
