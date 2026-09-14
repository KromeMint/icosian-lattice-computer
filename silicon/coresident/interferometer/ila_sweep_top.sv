`timescale 1ns/1ps
// RELIABLE readout console (ILA-based, no VIO). A fabric FSM sweeps lag (0..15) x node (0..119)
// with the arms FROZEN at the seed (identity); a wide-ish but modest ILA captures the sampler labels
// per (lag,node). Off-chip, fringe_score turns rd_base/rd_lag into the geometric-phase fringe and
// the seam (Q8 nodes invariant across lag vs non-seam nodes moving). ILA is proven reliable on this
// board (unlike the VIO); the interactive VIO console stays on the back burner.
//   probe0 = { rd_lag[6:0], rd_inj[6:0], rd_base[6:0], node[6:0], lag[3:0] }  (32 bits)
//   NB: 7+7+7+7+4 = 32. probe0 MUST be [31:0] and the ILA C_PROBE0_WIDTH=32, else the MSB of
//   rd_lag (the leftmost field) is silently truncated -> labels >=64 wrap -> garbage lag arm on the
//   high-index nodes (incl. Q8 74/119) -> a FAKE seam-negative. (Trap: tooling-artifacts-as-seams.)
module ila_sweep_top;
    localparam int NB=7;
    wire clk, resetn;
    bd_wrapper u_ps (.pl_clk0(clk), .pl_resetn0(resetn));
    wire rst = ~resetn;

    // one-shot load -> arms hold at seed (enable tied 0 => frozen)
    logic loaded; always_ff @(posedge clk) loaded <= rst ? 1'b0 : 1'b1;
    wire load = ~loaded & ~rst;
    logic [120*NB-1:0] seed, base_s, inj_s, lagged;
    genvar n; generate for (n=0;n<120;n=n+1) assign seed[n*NB +: NB]=n[NB-1:0]; endgenerate

    perm_inject_arm #(.NB(NB)) u_base (.clk,.rst,.load,.enable(1'b0),
        .seed(seed),.inj_en(1'b0),.inj_node(7'd0),.inj_val('0),.state(base_s));
    perm_inject_arm #(.NB(NB)) u_inj (.clk,.rst,.load,.enable(1'b0),
        .seed(seed),.inj_en(1'b0),.inj_node(7'd0),.inj_val('0),.state(inj_s));

    // sweep FSM: node 0..119 (inner), lag 0..15 (outer)
    logic [6:0] node; logic [3:0] lag;
    always_ff @(posedge clk) begin
        if (rst) begin node<=7'd0; lag<=4'd0; end
        else if (loaded) begin
            if (node==7'd119) begin node<=7'd0; lag <= (lag==4'd15)?4'd0:lag+4'd1; end
            else node <= node + 7'd1;
        end
    end
    lag_barrel #(.NB(NB),.KMAX(16)) u_lag (.s0(base_s),.k(lag),.sk(lagged));
    wire [6:0] rd_base = base_s[node*NB +: NB];
    wire [6:0] rd_inj  = inj_s [node*NB +: NB];
    wire [6:0] rd_lag  = lagged[node*NB +: NB];

    wire [31:0] probe0 = {rd_lag, rd_inj, rd_base, node, lag};
    ila_0 u_ila (.clk(clk), .probe0(probe0));
endmodule
