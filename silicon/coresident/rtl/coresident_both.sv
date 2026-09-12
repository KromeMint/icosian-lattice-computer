`timescale 1ns/1ps
// CO-RESIDENT, BOTH: the self-certifying substrate AND both programmable CPUs on ONE die.
//   * golden_machine_simd (N=8)  — ARITHMETIC C^15 = -I (value-exact certifier)
//   * prime_group_tick           — PERMUTATION sigma^15 = antipode (native, 0 DSP)
//        -> WHERE=WHAT cross-cert: value-index == perm-label (sigma and C are one element)
//   * perm_cpu                   — programmable GROUP-WORD CPU, loaded program -> antipode/15 ticks
//   * golden_reg_cpu             — programmable REGISTER-ISA CPU, factorial(5) = 120
// FSM: load all programs -> start all -> wait done/halted -> sweep rd_idx 0..119 while the CPUs
// hold their results, so one ILA capture carries the self-cert sweep + both CPU verdicts.
module coresident_both;
    localparam int W = 16, NB = 7;

    wire clk, resetn;
    bd_wrapper u_ps (.pl_clk0(clk), .pl_resetn0(resetn));
    wire rst = ~resetn;

    // ---------- arithmetic engine (certifier) ----------
    logic        load_I, a_start;
    logic [4:0]  nscans; logic [6:0] rd_idx;
    logic        a_busy, a_done, a_ovf;
    logic signed [8*W-1:0] rd_q; logic signed [W-1:0] rd_s; logic [4:0] scans_done;
    golden_machine_const #(.W(W)) u_arith (
        .clk(clk), .rst(rst), .load_I(load_I), .start(a_start), .nscans(nscans),
        .busy(a_busy), .done(a_done), .ovf(a_ovf),
        .rd_idx(rd_idx), .rd_q(rd_q), .rd_s(rd_s), .scans_done(scans_done));

    // ---------- permutation engine (native form) ----------
    logic              perm_load, perm_en;
    logic [120*NB-1:0] perm_identity, perm_state;
    genvar gi;
    generate for (gi=0; gi<120; gi=gi+1) begin: ident
        assign perm_identity[gi*NB +: NB] = gi[NB-1:0]; end
    endgenerate
    prime_group_tick #(.NODE_BITS(NB)) u_perm (
        .clk(clk), .rst(rst), .load(perm_load), .enable(perm_en),
        .state_in(perm_identity), .state_out(perm_state));
    logic [NB-1:0] perm_label; assign perm_label = perm_state[rd_idx*NB +: NB];

    // ---------- perm_cpu (group-word CPU) ----------
    logic [19:0] pc_img [0:3]; initial $readmemh("prog.hex", pc_img);
    logic          pc_rst, pc_run, pc_we; logic [7:0] pc_addr; logic [19:0] pc_wd;
    logic [NB-1:0] pc_state; logic [7:0] pc_pc; logic pc_halted; logic [7:0] pc_tick;
    perm_cpu #(.NB(NB), .IW(20), .PA(8)) u_permcpu (
        .clk(clk), .rst(pc_rst), .run(pc_run), .prog_we(pc_we),
        .prog_addr(pc_addr), .prog_wdata(pc_wd),
        .state(pc_state), .pc(pc_pc), .halted(pc_halted), .tick_count(pc_tick));

    // ---------- golden_reg_cpu (register-ISA CPU) ----------
    logic [31:0] rc_img [0:9]; initial $readmemh("prog_fact.hex", rc_img);
    logic          rc_rst, rc_run, rc_we; logic [7:0] rc_addr; logic [31:0] rc_wd;
    logic [7:0] rc_pc; logic rc_halted, rc_z, rc_sneg;
    logic signed [31:0] rc_ra, rc_rb;
    golden_reg_cpu #(.W(32), .IW(32), .PA(8)) u_regcpu (
        .clk(clk), .rst(rc_rst), .run(rc_run), .prog_we(rc_we),
        .prog_addr(rc_addr), .prog_wdata(rc_wd),
        .pc(rc_pc), .halted(rc_halted), .zflag(rc_z), .sflag_neg(rc_sneg),
        .r_out_a(rc_ra), .r_out_b(rc_rb), .out_sel(5'd1));

    // ---------- master FSM ----------
    typedef enum logic [3:0] {S0,S_LDPC,S_LDRC,S_LDI,S_GO,S_RUN,S_SWEEP} st_t;
    st_t st; logic [7:0] wct, lad;
    always_ff @(posedge clk) begin
        if (rst) begin
            st<=S0; wct<=0; lad<=0;
            load_I<=0; a_start<=0; nscans<=5'd15; rd_idx<=0;
            perm_load<=0; perm_en<=0;
            pc_rst<=1; pc_run<=0; pc_we<=0; pc_addr<=0; pc_wd<=0;
            rc_rst<=1; rc_run<=0; rc_we<=0; rc_addr<=0; rc_wd<=0;
        end else begin
            load_I<=0; a_start<=0; perm_load<=0; perm_en<=0;
            pc_we<=0; rc_we<=0; pc_rst<=0; rc_rst<=0;
            case (st)
                S0:    begin pc_rst<=1; rc_rst<=1; wct<=wct+1; if (wct==8'd10) begin st<=S_LDPC; lad<=0; end end
                S_LDPC:begin pc_we<=1; pc_addr<=lad; pc_wd<=pc_img[lad[1:0]];
                            if (lad==8'd3) begin st<=S_LDRC; lad<=0; end else lad<=lad+1; end
                S_LDRC:begin rc_we<=1; rc_addr<=lad; rc_wd<=rc_img[lad[3:0]];
                            if (lad==8'd9) begin st<=S_LDI; end else lad<=lad+1; end
                S_LDI: begin perm_load<=1; st<=S_GO; end   // file-image mode: keep the $readmemh 120-vertex carrier; load_I would overwrite it with a single identity seed + zeros (breaks the 120-node self-cert). Perm identity latch only.
                S_GO:  begin a_start<=1; pc_run<=1; rc_run<=1; st<=S_RUN; wct<=0; end
                S_RUN: begin
                            pc_run<=1; rc_run<=1;
                            if (scans_done < 5'd15) perm_en<=1;          // permutation 15 ticks
                            if (a_done) st<=S_SWEEP;                     // arith drives the phase
                       end
                S_SWEEP: rd_idx <= (rd_idx==7'd119) ? 7'd0 : rd_idx+7'd1; // CPUs hold their results
            endcase
        end
    end

    // probe0: arith value (self-cert). probe1: {perm_label, rd_s}. probe2: both CPU verdicts.
    //   probe2 layout (LSB first): [6:0]pc_state [14:7]pc_tick [15]pc_halted
    //                              [47:16]rc_reg1_a [48]rc_halted [49]rc_zflag
    wire [127:0] probe0 = rd_q;
    wire [31:0]  probe1 = { 9'b0, perm_label, rd_s };
    wire [63:0]  probe2 = { 14'b0, rc_z, rc_halted, rc_ra, pc_halted, pc_tick, pc_state };
    ila_0 u_ila (.clk(clk), .probe0(probe0), .probe1(probe1), .probe2(probe2));
endmodule
