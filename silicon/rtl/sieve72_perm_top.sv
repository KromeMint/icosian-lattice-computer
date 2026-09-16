`timescale 1ns/1ps
// Routable top for the permutation-readout sieve: PS-only BD supplies clock/reset, cells self-seed from ROM,
// the survivor pattern streams out (NP bits/cycle) to an ILA. Same wheel-30 strike as sieve72; readout is the
// tick/permutation (sieve72_perm_core), no arithmetic. For util/timing/power measurement.
module sieve72_perm_top;
    localparam int N=8640, PLATE=120, NP=N/PLATE;   // 72 plates x 120
    wire clk, resetn;
    bd_wrapper u_ps (.pl_clk0(clk), .pl_resetn0(resetn));
    wire rst = ~resetn;

    logic [7:0] seedrom [0:N-1];
    initial $readmemh("sieve72_seed.hex", seedrom);

    logic [7:0] wct;
    wire go = (wct >= 8'd20);
    always_ff @(posedge clk) begin
        if (rst) wct <= 8'd0;
        else if (wct < 8'd21) wct <= wct + 8'd1;
    end

    wire [NP-1:0] surv; wire valid, done;
    sieve72_perm_core #(.N(N), .PLATE(PLATE)) u_core (.clk(clk), .rst(rst), .go(go),
                                                      .seedrom(seedrom), .surv(surv), .valid(valid), .done(done));

    wire [71:0] probe0 = surv;                       // 72 survivor bits (pure wire slice; no reduction)
    ila_0 u_ila (.clk(clk), .probe0(probe0));
endmodule
