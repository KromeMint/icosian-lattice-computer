`timescale 1ns/1ps
// Co-resident scan-15: the two faces of C on one die.
//  * golden_machine_simd (N=8) — ARITHMETIC proof: node i -> C^15(vertex_i) = -vertex_i.
//  * prime_group_tick      — PERMUTATION: 120x7 labels, sigma applied per cycle, 0 DSP.
// FSM loads both, runs 15 (arithmetic scans / permutation ticks), then sweeps rd_idx 0..119
// so the ILA captures, per slot: rd_q (arith value), rd_s, perm_label (perm index).
// Cross-cert off-chip: the arith value-map and the perm label-map must be the SAME
// permutation (both = antipode) => sigma and C are one group element, on silicon.
module scan15_top_coresident;
    localparam int W  = 16;
    localparam int NB = 7;              // NODE_BITS

    wire clk, resetn;
    bd_wrapper u_ps (.pl_clk0(clk), .pl_resetn0(resetn));
    wire rst = ~resetn;

    // ---------- arithmetic engine (proof) ----------
    logic        load_I, start;
    logic [4:0]  nscans;
    logic [6:0]  rd_idx;
    logic        busy, done, ovf;
    logic signed [8*W-1:0] rd_q;
    logic signed [W-1:0]   rd_s;
    logic [4:0]  scans_done;

    golden_machine_simd #(.W(W), .N(8)) u_m (
        .clk(clk), .rst(rst), .load_I(load_I), .start(start),
        .nscans(nscans), .busy(busy), .done(done), .ovf(ovf),
        .rd_idx(rd_idx), .rd_q(rd_q), .rd_s(rd_s), .scans_done(scans_done)
    );

    // ---------- permutation engine (native form) ----------
    logic              perm_load, perm_en;
    logic [120*NB-1:0] perm_identity, perm_state;
    genvar gi;
    generate
        for (gi = 0; gi < 120; gi = gi + 1) begin : ident
            assign perm_identity[gi*NB +: NB] = gi[NB-1:0];   // slot i <- label i
        end
    endgenerate

    prime_group_tick #(.NODE_BITS(NB)) u_perm (
        .clk(clk), .rst(rst), .load(perm_load), .enable(perm_en),
        .state_in(perm_identity), .state_out(perm_state)
    );
    logic [NB-1:0] perm_label;
    assign perm_label = perm_state[rd_idx*NB +: NB];          // swept slot label

    // ---------- FSM: run both, then sweep ----------
    typedef enum logic [1:0] {S_WAIT, S_GO, S_RUN, S_SWEEP} st_t;
    st_t st;
    logic [7:0] wct;
    logic [4:0] pticks;

    always_ff @(posedge clk) begin
        if (rst) begin
            st <= S_WAIT; start <= 1'b0; load_I <= 1'b0;
            nscans <= 5'd15; rd_idx <= 7'd0; wct <= 8'd0;
            perm_load <= 1'b0; perm_en <= 1'b0; pticks <= 5'd0;
        end else begin
            start <= 1'b0; perm_load <= 1'b0; perm_en <= 1'b0;
            case (st)
                S_WAIT:  begin
                             wct <= wct + 8'd1;
                             if (wct == 8'd18) perm_load <= 1'b1;   // latch identity into perm
                             if (wct == 8'd20) st <= S_GO;
                         end
                S_GO:    if (!busy) begin start <= 1'b1; pticks <= 5'd0; st <= S_RUN; end
                S_RUN:   begin
                             if (pticks < 5'd15) begin perm_en <= 1'b1; pticks <= pticks + 5'd1; end
                             if (done) st <= S_SWEEP;              // arith 15 scans >> 15 cyc
                         end
                S_SWEEP: rd_idx <= (rd_idx == 7'd119) ? 7'd0 : rd_idx + 7'd1;
            endcase
        end
    end

    ila_0 u_ila (.clk(clk), .probe0(rd_q), .probe1(rd_s), .probe2(perm_label));
endmodule
