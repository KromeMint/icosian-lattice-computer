`timescale 1ns/1ps
// DUAL-RING CONSENSUS readout (72 plates = 36 forward + 36 inverse, cross-linked at the Q8 seams).
// Two CLEAN permutation rings run in lock-step from the same per-plate identity seed: coupled_ring_fwd
// (tick C) and coupled_ring_inv (C^-1). The forward<->inverse cross-links at the Q8 seams are READ
// taps (no hardcoded arbiter) so the tiebreak rule emerges from measurement. A one-shot contest is
// injected on the forward ring at t=0 (pair 0, node 0 -- a Q8 seam). A freeze-scan-advance FSM sweeps
// pair k=0..35 x Q8 cross-link tap {0,58,61,119} x tick t=0..29, capturing fwd & inv at each seam.
//   probe0 = { valid, t[4:0], k[5:0], tap[1:0], rd_fwd[6:0], rd_inv[6:0] } (28 bits, exact width)
// off-chip: agree = (rd_fwd==rd_inv); where they differ = the contest -> test tiebreak rules vs data.
module consensus_top;
    localparam int NP=36, NB=7, N=NP*120;
    localparam logic [1:0] LOAD=2'b00, SCAN=2'b01, ADV=2'b10;

    wire clk, resetn;
    bd_wrapper u_ps (.pl_clk0(clk), .pl_resetn0(resetn));
    wire rst = ~resetn;

    // per-plate identity seed (node index within plate), same for both rings
    logic [N*NB-1:0] seed;
    genvar gp,gn; generate for (gp=0;gp<NP;gp=gp+1) for (gn=0;gn<120;gn=gn+1)
        assign seed[(gp*120+gn)*NB +: NB] = gn[NB-1:0]; endgenerate

    logic [1:0] phase; logic [4:0] t; logic [7:0] idx;   // idx 0..143 = {k[5:0],tap[1:0]}
    logic booted; always_ff @(posedge clk) booted <= rst ? 1'b0 : 1'b1;
    wire [5:0] k   = idx[7:2];
    wire [1:0] tap = idx[1:0];

    always_ff @(posedge clk) begin
        if (rst | ~booted) begin phase<=LOAD; t<=5'd0; idx<=8'd0; end
        else case (phase)
            LOAD: begin phase<=SCAN; idx<=8'd0; end
            SCAN: if (idx==8'd143) begin idx<=8'd0; phase<=ADV; end else idx<=idx+8'd1;
            ADV:  begin
                      if (t==5'd29) begin t<=5'd0; phase<=LOAD; end
                      else          begin t<=t+5'd1;         phase<=SCAN; end
                      idx<=8'd0;
                  end
            default: phase<=LOAD;
        endcase
    end

    wire load   = (phase==LOAD);
    wire enable = (phase==ADV);
    wire do_inj = (phase==ADV) & (t==5'd0);     // one-shot contest on the forward ring
    wire valid  = (phase==SCAN);

    // Q8 cross-link tap node select
    logic [6:0] tapnode;
    always_comb case (tap) 2'd0: tapnode=7'd0; 2'd1: tapnode=7'd58; 2'd2: tapnode=7'd61; default: tapnode=7'd119; endcase
    wire [12:0] gnode = k*13'd120 + tapnode;

    logic [N*NB-1:0] fwd_s, inv_s;
    coupled_ring_fwd #(.NP(NP),.NB(NB)) u_fwd (.clk,.rst,.load,.enable,
        .inj_en(do_inj),.inj_gnode(13'd0),.inj_val(7'd127),.seed(seed),.state(fwd_s));
    coupled_ring_inv #(.NP(NP),.NB(NB)) u_inv (.clk,.rst,.load,.enable,
        .inj_en(1'b0),.inj_gnode(13'd0),.inj_val('0),.seed(seed),.state(inv_s));

    wire [6:0] rd_fwd = fwd_s[gnode*NB +: NB];
    wire [6:0] rd_inv = inv_s[gnode*NB +: NB];
    wire [27:0] probe0 = {valid, t, k, tap, rd_fwd, rd_inv}; // 1+5+6+2+7+7 = 28
    ila_0 u_ila (.clk(clk), .probe0(probe0));
endmodule
