// golden_verdict_seq -- SEQUENTIAL residual comparator for the packet view.
//
// This is the part with no precedent, and the reason the "cheap override"
// framing was only half the story. Comparing two packet arms means comparing
// two 1,080-word memories. The combinational form is 17,280 bits at W=16 and
// the readout discipline forbids it: ONE NARROW VERDICT, never state (wide
// state exposure is what "sank the earlier 4-engine build"). So the compare
// is a sequential accumulator.
//
// CADENCE: node-at-a-time, 120 cycles -- the SAME length as one scan. The
// comparator therefore runs at exactly the arm's own tick cadence, which is
// why node-sequential was chosen over word-sequential (1,080 cycles, 9x
// slower, no benefit). The 9-word compare per cycle is an internal XOR tree.
//
// WHAT LEAVES: 32 bits. Nothing else.
//   [31]    diff_any      -- any residual at all
//   [30:24] first_node    -- lowest node index that differs
//   [23:20] first_word    -- lowest differing word within that node (0..8)
//   [19:13] diff_nodes    -- count of differing nodes (0..120)
//   [12:2]  diff_words    -- count of differing words (0..1080)
//   [1:0]   reserved
//
// The framework's own normalized arithmetic: A vs B -> residual, 0 <=> equivalent.
// This module computes the residual's SUPPORT, not its magnitude.
//
// HAILO 040104Z NOV 26
module golden_verdict_seq #(
    parameter int W = 16
) (
    input  logic                  clk,
    input  logic                  rst,
    input  logic                  start,
    output logic [6:0]            cmp_idx,     // drives BOTH arms' rd_idx
    input  logic signed [8*W-1:0] a_q,
    input  logic signed [W-1:0]   a_s,
    input  logic signed [8*W-1:0] b_q,
    input  logic signed [W-1:0]   b_s,
    output logic                  busy,
    output logic                  vdone,
    output logic [31:0]           verdict
);
    logic        run;
    logic        any;
    logic [6:0]  fnode;
    logic [3:0]  fword;
    logic [6:0]  nnodes;
    logic [10:0] nwords;

    // --- the 9-word residual support for the node under the pointer -----
    logic [8:0] dmask;
    always_comb begin
        for (int k = 0; k < 8; k++)
            dmask[k] = (a_q[k*W +: W] != b_q[k*W +: W]);
        dmask[8] = (a_s != b_s);
    end

    wire node_diff = |dmask;

    logic [3:0] lowest;              // lowest set bit of dmask, 9 if none
    always_comb begin
        lowest = 4'd9;
        for (int k = 8; k >= 0; k--)
            if (dmask[k]) lowest = 4'(k);
    end

    logic [3:0] pop;                 // popcount of a 9-bit mask: 0..9
    always_comb begin
        pop = '0;
        for (int k = 0; k < 9; k++)
            pop = pop + 4'(dmask[k]);
    end

    assign verdict = {any, fnode, fword, nnodes, nwords, 2'b00};
    assign busy    = run;

    always_ff @(posedge clk) begin
        if (rst) begin
            run <= 1'b0; vdone <= 1'b0; cmp_idx <= '0;
            any <= 1'b0; fnode <= '0; fword <= 4'd9;
            nnodes <= '0; nwords <= '0;
        end else if (start && !run) begin
            run <= 1'b1; vdone <= 1'b0; cmp_idx <= '0;
            any <= 1'b0; fnode <= '0; fword <= 4'd9;
            nnodes <= '0; nwords <= '0;
        end else if (run) begin
            if (node_diff) begin
                if (!any) begin        // first differing node wins, latch once
                    any   <= 1'b1;
                    fnode <= cmp_idx;
                    fword <= lowest;
                end
                nnodes <= nnodes + 7'd1;
                nwords <= nwords + 11'(pop);
            end
            if (cmp_idx == 7'd119) begin
                run   <= 1'b0;
                vdone <= 1'b1;
            end else
                cmp_idx <= cmp_idx + 7'd1;
        end
    end
endmodule
