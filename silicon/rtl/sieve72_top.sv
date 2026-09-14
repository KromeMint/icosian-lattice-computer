`timescale 1ns/1ps
// 72-plate wheel-30 sieve on silicon (lean native cell). N = 8640 = 72 plates x 120 candidates.
// Each cell SELF-SEEDS from its own ROM slot (no 8640:1 seed mux), computes the native wheel-30 strike
// (divisible by 2,3,5, prime itself exempt), and marks on the SIEVE pulse. Survivor count + XOR-index
// checksum -> ILA. Native wheel-30 only (2,3,5); carried {7,11,13} omitted so 72 plates fit the xck26.
//
// FIX 142031Z SEP 26: the reduction (survivor popcount + XOR checksum) is now SEQUENTIAL, inside
// sieve72_core -- one cell/cycle, register-accumulated. The prior version did it as a single-cycle
// combinational serial-accumulate over all 8640 cells (an 8640-deep ripple-add cone) which detonated
// Cross-Boundary & Area Optimization (a >9h synth stall) and could never close timing. The sequential
// core is verilated PASS (count/chk == reference). Cell/strike logic unchanged from the verified M1.
module sieve72_top;
    localparam int N = 8640;

    wire clk, resetn;
    bd_wrapper u_ps (.pl_clk0(clk), .pl_resetn0(resetn));
    wire rst = ~resetn;

    logic [7:0] seedrom [0:N-1];
    initial $readmemh("sieve72_seed.hex", seedrom);

    // start pulse: assert `go` a few cycles after reset (level-hold; core leaves S_WAIT on first go)
    logic [7:0] wct;
    wire go = (wct >= 8'd20);
    always_ff @(posedge clk) begin
        if (rst) wct <= 8'd0;
        else if (wct < 8'd21) wct <= wct + 8'd1;
    end

    wire [13:0] count; wire [15:0] chk; wire done;
    sieve72_core #(.N(N)) u_core (.clk(clk), .rst(rst), .go(go), .seedrom(seedrom),
                                  .count(count), .chk(chk), .done(done));

    wire [31:0] probe0 = {1'b0, done, chk, count};   // {pad, done, chk[15:0], count[13:0]}
    ila_0 u_ila (.clk(clk), .probe0(probe0));
endmodule
