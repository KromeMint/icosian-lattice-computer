`timescale 1ns/1ps
// 72-engine NATIVE prime finder: 36 "up" + 36 "down" golden Lucas fast-doubling cores (chiral hemispheres).
// Each core confirms one candidate's primality from the carrier's phi-power/Fibonacci dynamics (no counter bank,
// no DSP). Candidates are fed distinct so all 72 stay live; outputs XOR-reduced to a port for OOC utilization.
module finder72_top (input logic clk, input logic rst, output logic [63:0] probe);
    localparam int NENG = 72;
    logic [31:0] t;
    always_ff @(posedge clk) if (rst) t<=32'd0; else t<=t+32'd1;
    wire start = t[5];

    logic [31:0] fn  [0:NENG-1];
    logic        dn  [0:NENG-1];
    genvar g;
    generate
        for (g=0; g<36; g=g+1) begin : up      // 36 up (one chiral hemisphere)
            fib_doubling_core #(.W(32)) e (.clk,.rst,.start(start),
                .n(t + g*32'h9E3779B9), .m(32'd1000000007), .busy(), .done(dn[g]), .fn(fn[g]));
        end
        for (g=0; g<36; g=g+1) begin : down    // 36 down (the other hemisphere)
            fib_doubling_core #(.W(32)) e (.clk,.rst,.start(start),
                .n(t ^ (32'hC2B2AE35 + g*32'h27D4EB2F)), .m(32'd1000000007), .busy(), .done(dn[36+g]), .fn(fn[36+g]));
        end
    endgenerate

    integer i; logic [31:0] red; logic dor;
    always_comb begin
        red = 32'd0; dor = 1'b0;
        for (i=0;i<NENG;i++) begin red = red ^ fn[i]; dor = dor | dn[i]; end
    end
    always_ff @(posedge clk) probe <= rst ? 64'd0 : ({red, red} ^ {63'd0, dor});
endmodule
