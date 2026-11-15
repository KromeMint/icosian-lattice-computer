`timescale 1ns/1ps
// ENUMERATION VIA THE DYNAMIC MEMORY (CO architecture, sim validation).
// The recurrence sieve generates up to 8 survivors/tick (the 8 wheel-30 spokes). Instead of streaming them
// off-chip (the "4 Gbit/s wall"), each survivor is PUSHED DOWN its own radial phi^{2s} shell stack in ONE
// tick (per-spoke enqueue, 8-wide, single-cycle) and later RECALLED with bounded latency (<= RECALL_LAG,
// the belt period) by the "next scale stack below" -- an 8-wide drain that reconstructs the enumerated
// survivor VALUES. PASS = the drained-through-memory stream reproduces the sieve's own count+checksum exactly
// (lossless), with zero drops and occupancy bounded below the shell depth, INDEPENDENT of window size.
module sieve_enum_core_dram #(
    parameter int N0=2, parameter int NMAX=8642,
    parameter int DEPTH=93,          // radial shells per spoke (phi^{2s}, NS)
    parameter int RECALL_LAG=30      // belt period: drain lags enqueue by up to this (standing recall)
)(
    input  logic        clk, rst, go,
    output logic [23:0] count_ref,   // survivors as GENERATED (inline reference)
    output logic [23:0] chk_ref,
    output logic [23:0] count_out,   // survivors as ENUMERATED (drained through the memory)
    output logic [23:0] chk_out,
    output logic [23:0] drops,       // enqueue-on-full events (must be 0)
    output logic [15:0] max_occ,     // peak per-spoke shell occupancy (must be < DEPTH)
    output logic [23:0] max_lat,     // peak enqueue->recall latency in ticks
    output logic        done
);
    localparam int NSP=8;
    localparam logic [23:0] N_SEED  [0:NSP-1] = '{24'd31,24'd7,24'd11,24'd13,24'd17,24'd19,24'd23,24'd29};
    localparam logic [2:0]  C7_SEED [0:NSP-1] = '{3'd3,3'd0,3'd4,3'd6,3'd3,3'd5,3'd2,3'd1};
    localparam logic [3:0]  C11_SEED[0:NSP-1] = '{4'd9,4'd7,4'd0,4'd2,4'd6,4'd8,4'd1,4'd7};
    localparam logic [3:0]  C13_SEED[0:NSP-1] = '{4'd5,4'd7,4'd11,4'd0,4'd4,4'd6,4'd10,4'd3};

    logic [23:0] n [0:NSP-1]; logic [2:0] c7 [0:NSP-1]; logic [3:0] c11 [0:NSP-1]; logic [3:0] c13 [0:NSP-1];

    // per-spoke radial shell stacks (circular FIFO): value + enqueue-tick (for latency)
    // ⚑ BRAM-MAPPED (MILESTONE.md §7: "BRAM-map the enumeration shells -- the last FF drop").
    //   LEGITIMATE here where SRL was not: a FIFO's INTERIOR need not be individually visible --
    //   only enqueue and dequeue are touched. CARRIER state must stay in FF; a BUFFER need not.
    (* ram_style = "distributed" *) logic [23:0] fval [0:NSP-1][0:DEPTH-1];
    (* ram_style = "distributed" *) logic [23:0] ftk  [0:NSP-1][0:DEPTH-1];
    logic [7:0]  head [0:NSP-1], tail [0:NSP-1], occ [0:NSP-1];

    typedef enum logic [1:0] {S_WAIT,S_RUN,S_DRAIN,S_DONE} st_t;
    st_t st = S_WAIT;
    logic [23:0] tk;

    // survivor generation (recurrence)
    logic [NSP-1:0] alive_v; logic surv [0:NSP-1]; logic [23:0] idx [0:NSP-1];
    genvar g;
    generate for (g=0; g<NSP; g=g+1) begin : sp
        wire strike = (c7[g]==3'd0 && n[g]!=24'd7)|(c11[g]==4'd0 && n[g]!=24'd11)|(c13[g]==4'd0 && n[g]!=24'd13);
        assign alive_v[g] = (n[g] < NMAX);
        assign surv[g]    = (st==S_RUN) & alive_v[g] & ~strike;
        assign idx[g]     = n[g] - N0[23:0];
    end endgenerate
    wire any_alive = |alive_v;
    wire drain_en  = (st==S_DRAIN) || (st==S_RUN && tk >= RECALL_LAG);

    // ---- combinational aggregates for this cycle ----
    logic        do_pop  [0:NSP-1];
    logic        do_push [0:NSP-1];
    logic        space   [0:NSP-1];
    logic [7:0]  occ_nxt [0:NSP-1];
    logic [3:0]  gen_cnt, pop_cnt, push_cnt, drop_cnt;
    logic [23:0] gen_xor, pop_xor;
    logic [23:0] lat_max_c;
    logic        any_occ_nxt;
    integer i;
    always_comb begin
        gen_cnt=0; pop_cnt=0; push_cnt=0; drop_cnt=0; gen_xor=0; pop_xor=0; lat_max_c=0; any_occ_nxt=1'b0;
        for (i=0;i<NSP;i++) begin
            do_pop[i]  = drain_en && (occ[i] != 8'd0);
            do_push[i] = (st==S_RUN) && surv[i];
            space[i]   = ((occ[i] - (do_pop[i]?8'd1:8'd0)) < DEPTH[7:0]);
            // generated (reference)
            if (surv[i]) begin gen_cnt=gen_cnt+4'd1; gen_xor=gen_xor ^ idx[i]; end
            // drained (enumerated)
            if (do_pop[i]) begin
                pop_cnt=pop_cnt+4'd1; pop_xor=pop_xor ^ fval[i][head[i]];
                if ((tk - ftk[i][head[i]]) > lat_max_c) lat_max_c = tk - ftk[i][head[i]];
            end
            if (do_push[i]) begin
                if (space[i]) push_cnt=push_cnt+4'd1; else drop_cnt=drop_cnt+4'd1;
            end
            occ_nxt[i] = occ[i] - (do_pop[i]?8'd1:8'd0) + ((do_push[i]&&space[i])?8'd1:8'd0);
            if (occ_nxt[i] != 8'd0) any_occ_nxt = 1'b1;
        end
    end

    integer j;
    always_ff @(posedge clk) begin
        if (rst) begin
            st<=S_WAIT; done<=1'b0; tk<=0;
            count_ref<=24'd3; chk_ref<=24'd2; count_out<=24'd3; chk_out<=24'd2;
            drops<=0; max_occ<=0; max_lat<=0;
            for (j=0;j<NSP;j++) begin head[j]<=0; tail[j]<=0; occ[j]<=0; end
        end else case (st)
            S_WAIT: if (go) begin
                st<=S_RUN; done<=1'b0; tk<=0;
                count_ref<=24'd3; chk_ref<=24'd2; count_out<=24'd3; chk_out<=24'd2;
                drops<=0; max_occ<=0; max_lat<=0;
                for (j=0;j<NSP;j++) begin
                    n[j]<=N_SEED[j]; c7[j]<=C7_SEED[j]; c11[j]<=C11_SEED[j]; c13[j]<=C13_SEED[j];
                    head[j]<=0; tail[j]<=0; occ[j]<=0;
                end
            end
            S_RUN, S_DRAIN: begin
                // reference (generated) + enumerated (drained) accumulators
                count_ref <= count_ref + {20'd0,gen_cnt};   chk_ref <= chk_ref ^ gen_xor;
                count_out <= count_out + {20'd0,pop_cnt};   chk_out <= chk_out ^ pop_xor;
                drops     <= drops + {20'd0,drop_cnt};
                if (lat_max_c > max_lat) max_lat <= lat_max_c;
                // pointer + memory updates per spoke
                for (j=0;j<NSP;j++) begin
                    if (do_pop[j])  head[j] <= (head[j]==DEPTH[7:0]-8'd1)?8'd0:head[j]+8'd1;
                    if (do_push[j] && space[j]) begin
                        fval[j][tail[j]] <= idx[j];
                        ftk [j][tail[j]] <= tk;
                        tail[j] <= (tail[j]==DEPTH[7:0]-8'd1)?8'd0:tail[j]+8'd1;
                    end
                    occ[j] <= occ_nxt[j];
                    if (occ_nxt[j] > max_occ[7:0]) max_occ <= {8'd0, occ_nxt[j]};
                    // advance the spoke (generation only, while alive)
                    if (st==S_RUN && n[j] < NMAX[23:0]) begin
                        n[j]   <= n[j] + 24'd30;
                        c7[j]  <= (c7[j] >=3'd5)?(c7[j] -3'd5):(c7[j] +3'd2);
                        c11[j] <= (c11[j]>=4'd3)?(c11[j]-4'd3):(c11[j]+4'd8);
                        c13[j] <= (c13[j]>=4'd9)?(c13[j]-4'd9):(c13[j]+4'd4);
                    end
                end
                tk <= tk + 24'd1;
                if (st==S_RUN) begin
                    if (!any_alive) st <= S_DRAIN;
                end else begin // S_DRAIN
                    if (!any_occ_nxt) begin st<=S_DONE; done<=1'b1; end
                end
            end
            S_DONE: done<=1'b1;
            default: st<=S_WAIT;
        endcase
    end
endmodule
