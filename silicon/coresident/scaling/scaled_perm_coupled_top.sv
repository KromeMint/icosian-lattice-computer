// minimal-I/O wrapper for the coupled seam-crossing permutation (internal seed).
module scaled_perm_coupled_top #(parameter int NP=72, parameter int NB=7)
    (input logic clk, input logic rst, input logic enable, output logic [NB-1:0] probe);
    logic [NB-1:0] ctr; always_ff @(posedge clk) ctr <= rst?'0:ctr+1'b1;
    logic [120*NB-1:0] seed; genvar n;
    generate for (n=0;n<120;n=n+1) assign seed[n*NB +: NB] = ctr ^ n[NB-1:0]; endgenerate
    logic loaded; always_ff @(posedge clk) loaded <= rst?1'b0:1'b1;
    scaled_perm_coupled #(.NP(NP),.NB(NB)) u (.clk(clk),.rst(rst),.load(~loaded),.enable(enable),.seed(seed),.probe(probe));
endmodule
