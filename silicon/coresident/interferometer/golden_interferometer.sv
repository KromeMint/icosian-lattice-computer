// golden_interferometer -- <read| U^t |inject> on the PACKET view.
//
// Two identical packet arms from the SAME init image. One is perturbed by a
// single scan-aligned injection; the other is not. The residual between them
// is the measurement. This is the compute model stated as hardware: the
// answer is not in either arm, it is in the difference.
//
// The arms are run, then compared AT REST. They cannot be compared live:
// a packet tick is 120 cycles and a label tick is 1, so the views are in
// different time -- but these are two PACKET arms, so they are in the SAME
// time and the only reason to compare at rest is that the comparator needs
// the read ports.
//
// TOP-LEVEL READOUT: 32 bits of verdict. No state leaves.
//
// HAILO 040104Z NOV 26
module golden_interferometer #(
    parameter int W = 16,
    parameter string INIT = "machine_init.hex"
) (
    input  logic        clk,
    input  logic        rst,
    input  logic        start,
    input  logic [4:0]  nscans,
    input  logic [6:0]  inj_node,
    input  logic [4:0]  inj_tick,
    input  logic        inj_en,
    input  logic signed [8*W-1:0] inj_q,
    input  logic signed [W-1:0]   inj_s,
    output logic        busy,
    output logic        done,
    output logic        ovf,
    output logic        inj_fired,
    output logic [31:0] verdict
);
    logic [6:0] cmp_idx;
    logic signed [8*W-1:0] rq, pq;
    logic signed [W-1:0]   rs, ps;
    logic r_busy, r_done, r_ovf, p_busy, p_done, p_ovf;
    logic [4:0] r_sd, p_sd;
    logic r_fired;

    // reference arm: injection port present but tied off
    golden_machine_inject #(.W(W), .INIT(INIT)) u_ref (
        .clk(clk), .rst(rst), .start(start), .nscans(nscans),
        .busy(r_busy), .done(r_done), .ovf(r_ovf),
        .inj_en(1'b0), .inj_node(7'd0), .inj_tick(5'd0),
        .inj_q('0), .inj_s('0), .inj_fired(r_fired),
        .rd_idx(cmp_idx), .rd_q(rq), .rd_s(rs), .scans_done(r_sd)
    );

    // probe arm: same image, one perturbation
    golden_machine_inject #(.W(W), .INIT(INIT)) u_prb (
        .clk(clk), .rst(rst), .start(start), .nscans(nscans),
        .busy(p_busy), .done(p_done), .ovf(p_ovf),
        .inj_en(inj_en), .inj_node(inj_node), .inj_tick(inj_tick),
        .inj_q(inj_q), .inj_s(inj_s), .inj_fired(inj_fired),
        .rd_idx(cmp_idx), .rd_q(pq), .rd_s(ps), .scans_done(p_sd)
    );

    logic v_start, v_busy, v_done;
    logic armed_cmp;

    golden_verdict_seq #(.W(W)) u_cmp (
        .clk(clk), .rst(rst), .start(v_start), .cmp_idx(cmp_idx),
        .a_q(rq), .a_s(rs), .b_q(pq), .b_s(ps),
        .busy(v_busy), .vdone(v_done), .verdict(verdict)
    );

    assign busy = r_busy | p_busy | v_busy;
    assign ovf  = r_ovf  | p_ovf;
    assign done = v_done;

    // kick the comparator one cycle after BOTH arms are at rest
    always_ff @(posedge clk) begin
        if (rst) begin
            v_start <= 1'b0; armed_cmp <= 1'b0;
        end else if (start) begin
            v_start <= 1'b0; armed_cmp <= 1'b1;
        end else if (armed_cmp && r_done && p_done) begin
            v_start   <= 1'b1;
            armed_cmp <= 1'b0;
        end else
            v_start <= 1'b0;
    end
endmodule
