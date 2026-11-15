// golden_machine_inject_loop -- THE BOARD CANDIDATE.
// golden_machine_const VERBATIM (its 120-iteration CONSTANT-index write kept)
// with the scan-aligned injection mux added. Nothing else changed, so the
// delta against util_carrier_machine16.rpt is the MUX ALONE.
//
// WHY THIS AND NOT golden_machine_inject: measured 040243Z, the direct
// variable-index write I had substituted costs +13,574 LUT (12,863 -> 26,437)
// because it demands a 1,080-deep address decode. The for-loop gives Vivado
// 120 constant-indexed writes under a one-hot enable. I had changed it only
// to satisfy VERILATOR (BLKLOOPINIT) and documented it as free. It was not.
// ⚠ CONSEQUENCE: this arm CANNOT be Verilated. Verify it with iverilog.
// ⚠ load_I IS RETAINED HERE so the delta is the mux and nothing else. The
//   board arm should drop it -- the capstone refuses it, it is the desync
//   path -- and that removal is priced separately as arm E.
// HAILO 040310Z NOV 26
// Clocked schedule of holonomic C. One golden_tick, 120-slot file.
// In-place: nxt[idx] <= C(mem[idx]); commit mem <= nxt.
// One scan + one commit = one carrier tick (REVIEW-0066).
// NOT dest-write. NOT a bus. GENERIC NETLIST / schedule.
// File image via $readmemh — iverilog drops variable-index NBA
// (load of node 0 measured mem[0]=0).
module golden_machine_inject_loop #(
    parameter int W = 16
) (
    input  logic                  clk,
    input  logic                  rst,
    input  logic                  load_I,
    input  logic                  start,
    input  logic [4:0]            nscans,
    output logic                  busy,
    output logic                  done,
    output logic                  ovf,
    input  logic                  inj_en,
    input  logic [6:0]            inj_node,
    input  logic [4:0]            inj_tick,
    input  logic signed [8*W-1:0] inj_q,
    input  logic signed [W-1:0]   inj_s,
    output logic                  inj_fired,
    input  logic [6:0]            rd_idx,
    output logic signed [8*W-1:0] rd_q,
    output logic signed [W-1:0]   rd_s,
    output logic [4:0]            scans_done
);
    localparam int DEPTH = 120 * 9;

    logic signed [W-1:0] mem    [0:DEPTH-1];
    logic signed [W-1:0] init_v [0:DEPTH-1];

    initial $readmemh("generated/machine_init.hex", init_v);
    initial $readmemh("generated/machine_init.hex", mem);

    logic [6:0] idx;
    logic [4:0] left;
    logic [1:0] st;
    localparam logic [1:0] ST_IDLE = 2'd0;
    localparam logic [1:0] ST_SCAN = 2'd1;

    logic signed [8*W-1:0] t_in, t_out;
    logic signed [W-1:0]   ts_in, ts_out;
    logic                  t_ovf;
    integer                li;

    wire [10:0] rbase = idx    * 9;
    wire [10:0] vbase = rd_idx * 9;

    assign t_in[0*W +: W] = mem[rbase + 0];
    assign t_in[1*W +: W] = mem[rbase + 1];
    assign t_in[2*W +: W] = mem[rbase + 2];
    assign t_in[3*W +: W] = mem[rbase + 3];
    assign t_in[4*W +: W] = mem[rbase + 4];
    assign t_in[5*W +: W] = mem[rbase + 5];
    assign t_in[6*W +: W] = mem[rbase + 6];
    assign t_in[7*W +: W] = mem[rbase + 7];
    assign ts_in          = mem[rbase + 8];

    golden_tick_const #(.W(W)) u_tick (
        .q_in(t_in), .s_in(ts_in),
        .q_out(t_out), .s_out(ts_out), .ovf(t_ovf)
    );

    // ==== THE INJECTION: one 144-bit mux, fanned out to 120 constant
    // write sites. Mirrors perm_inject_arm: override AFTER the tick, same
    // cycle, never a load. One-shot via `armed`.
    logic armed;
    wire use_inj = armed && inj_en && (idx == inj_node) && (scans_done == inj_tick);
    wire signed [8*W-1:0] wr_q = use_inj ? inj_q : t_out;
    wire signed [W-1:0]   wr_s = use_inj ? inj_s : ts_out;
    // ===================================================================

    assign rd_q[0*W +: W] = mem[vbase + 0];
    assign rd_q[1*W +: W] = mem[vbase + 1];
    assign rd_q[2*W +: W] = mem[vbase + 2];
    assign rd_q[3*W +: W] = mem[vbase + 3];
    assign rd_q[4*W +: W] = mem[vbase + 4];
    assign rd_q[5*W +: W] = mem[vbase + 5];
    assign rd_q[6*W +: W] = mem[vbase + 6];
    assign rd_q[7*W +: W] = mem[vbase + 7];
    assign rd_s           = mem[vbase + 8];

    always_ff @(posedge clk) begin
        if (rst) begin
            st         <= ST_IDLE;
            busy       <= 1'b0;
            done       <= 1'b0;
            ovf        <= 1'b0;
            idx        <= '0;
            left       <= '0;
            scans_done <= '0;
            armed      <= 1'b1;
            inj_fired  <= 1'b0;
            // FSM only. Re-copy of init_v into mem via for-loop NBA is
            // dropped by iverilog on the second rst (measured: mem stayed
            // at C(v_0)). File image is $readmemh / TB poke.
        end else if (load_I && st == ST_IDLE) begin
            mem[0] <= 16'sd1;
            mem[1] <= '0;
            mem[2] <= '0;
            mem[3] <= '0;
            mem[4] <= '0;
            mem[5] <= '0;
            mem[6] <= '0;
            mem[7] <= '0;
            mem[8] <= '0;
            for (li = 9; li < DEPTH; li = li + 1)
                mem[li] <= '0;
            done <= 1'b0;
        end else if (start && st == ST_IDLE && nscans != 0) begin
            st         <= ST_SCAN;
            busy       <= 1'b1;
            done       <= 1'b0;
            ovf        <= 1'b0;
            idx        <= '0;
            left       <= nscans;
            scans_done <= '0;
        end else if (st == ST_SCAN) begin
            // In-place: C(q_i) depends only on q_i. Writing slot i does not
            // change slot j. One scan = one carrier tick (schedule).
            for (li = 0; li < 120; li = li + 1) begin
                if (idx == li) begin
                    mem[li*9 + 0] <= wr_q[0*W +: W];
                    mem[li*9 + 1] <= wr_q[1*W +: W];
                    mem[li*9 + 2] <= wr_q[2*W +: W];
                    mem[li*9 + 3] <= wr_q[3*W +: W];
                    mem[li*9 + 4] <= wr_q[4*W +: W];
                    mem[li*9 + 5] <= wr_q[5*W +: W];
                    mem[li*9 + 6] <= wr_q[6*W +: W];
                    mem[li*9 + 7] <= wr_q[7*W +: W];
                    mem[li*9 + 8] <= wr_s;
                end
            end
            if (use_inj) begin
                armed     <= 1'b0;
                inj_fired <= 1'b1;
            end
            ovf <= ovf | t_ovf;
            if (idx == 7'd119) begin
                scans_done <= scans_done + 5'd1;
                if (left == 5'd1) begin
                    st   <= ST_IDLE;
                    busy <= 1'b0;
                    done <= 1'b1;
                end else begin
                    left <= left - 5'd1;
                    idx  <= '0;
                    st   <= 2'd2; // ST_GAP: one dead cycle between scans
                end
            end else
                idx <= idx + 7'd1;
        end else if (st == 2'd2) begin
            st <= ST_SCAN;
        end
    end
endmodule
