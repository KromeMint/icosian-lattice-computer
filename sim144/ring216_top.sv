`timescale 1ns/1ps
// THE 216 GENERAL ENGINE -- the working 72-plate dual-ring article scaled to NP=108.
// 216 plates = 108 forward (tick C) + 108 inverse (C^-1), cross-linked at the 12 Q8 seam nodes.
// Faithful to silicon/coresident/interferometer/consensus_top.sv; only the widths change.
//   NP 36 -> 108 : k needs 7 bits, idx sweeps 108*4 = 432, gnode needs 14 bits
//   probe0 = {valid, t[4:0], k[6:0], tap[1:0], rd_fwd[6:0], rd_inv[6:0]} = 29 bits
// Both rings run in lock-step from the same per-plate identity seed. The forward<->inverse
// cross-links at the Q8 seams are READ TAPS -- no hardcoded arbiter, the tiebreak emerges.
module ring216_top;
    localparam int NP=108, NB=7, N=NP*120;
    localparam logic [1:0] LOAD=2'b00, SCAN=2'b01, ADV=2'b10;

    wire clk, resetn;
    bd_wrapper u_ps (.pl_clk0(clk), .pl_resetn0(resetn));
    wire rst = ~resetn;

    logic [N*NB-1:0] seed;
    genvar gp,gn; generate for (gp=0;gp<NP;gp=gp+1) for (gn=0;gn<120;gn=gn+1)
        assign seed[(gp*120+gn)*NB +: NB] = gn[NB-1:0]; endgenerate

    logic [1:0] phase; logic [4:0] t; logic [8:0] idx;   // idx 0..431 = {k[6:0],tap[1:0]}
    logic booted; always_ff @(posedge clk) booted <= rst ? 1'b0 : 1'b1;
    wire [6:0] k   = idx[8:2];
    wire [1:0] tap = idx[1:0];

    always_ff @(posedge clk) begin
        if (rst | ~booted) begin phase<=LOAD; t<=5'd0; idx<=9'd0; end
        else case (phase)
            LOAD: begin phase<=SCAN; idx<=9'd0; end
            SCAN: if (idx==9'd431) begin idx<=9'd0; phase<=ADV; end else idx<=idx+9'd1;
            ADV:  begin
                      if (t==5'd29) begin t<=5'd0; phase<=LOAD; end
                      else          begin t<=t+5'd1;         phase<=SCAN; end
                      idx<=9'd0;
                  end
            default: phase<=LOAD;
        endcase
    end

    wire load   = (phase==LOAD);
    wire enable = (phase==ADV);
    wire do_inj = (phase==ADV) & (t==5'd0);     // one-shot contest on the forward ring
    wire valid  = (phase==SCAN);

    logic [6:0] tapnode;
    always_comb case (tap) 2'd0: tapnode=7'd0; 2'd1: tapnode=7'd58; 2'd2: tapnode=7'd61; default: tapnode=7'd119; endcase
    wire [13:0] gnode = k*14'd120 + tapnode;

    logic [N*NB-1:0] fwd_s, inv_s;
    ring216_fwd #(.NP(NP),.NB(NB)) u_fwd (.clk,.rst,.load,.enable,
        .inj_en(do_inj),.inj_gnode(14'd0),.inj_val(7'd127),.seed(seed),.state(fwd_s));
    ring216_inv #(.NP(NP),.NB(NB)) u_inv (.clk,.rst,.load,.enable,
        .inj_en(1'b0),.inj_gnode(14'd0),.inj_val('0),.seed(seed),.state(inv_s));

    wire [6:0] rd_fwd = fwd_s[gnode*NB +: NB];
    wire [6:0] rd_inv = inv_s[gnode*NB +: NB];
    wire [28:0] probe0 = {valid, t, k, tap, rd_fwd, rd_inv};   // 1+5+7+2+7+7 = 29
    ila_0 u_ila (.clk(clk), .probe0(probe0));
endmodule
