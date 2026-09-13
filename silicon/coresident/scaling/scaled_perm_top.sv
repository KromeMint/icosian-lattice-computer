// Minimal-I/O wrapper so place+route tests ROUTING, not I/O-pin count.
// seed is generated INTERNALLY from a small counter (no 840-bit external port); only
// clk/rst/enable in, probe out. Functionally arbitrary — this exists to measure place+route.
module scaled_perm_top #(parameter int NP = 12, parameter int NB = 7) (
    input  logic          clk,
    input  logic          rst,
    input  logic          enable,
    output logic [NB-1:0] probe
);
    logic [NB-1:0] ctr;
    always_ff @(posedge clk) ctr <= rst ? '0 : ctr + 1'b1;
    logic [120*NB-1:0] seed;
    genvar n;
    generate for (n = 0; n < 120; n = n + 1) begin : mk
        assign seed[n*NB +: NB] = ctr ^ n[NB-1:0];
    end endgenerate
    logic loaded;
    always_ff @(posedge clk) loaded <= rst ? 1'b0 : 1'b1;   // load pulse on first cycle
    scaled_perm #(.NP(NP), .NB(NB)) u (
        .clk(clk), .rst(rst), .load(~loaded), .enable(enable), .seed(seed), .probe(probe));
endmodule
