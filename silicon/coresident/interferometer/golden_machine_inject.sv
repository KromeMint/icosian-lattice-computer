// golden_machine_inject -- the PACKET-view arm with a SCAN-ALIGNED injection.
//
// This is golden_machine_const (rtl/golden_machine_const.sv) with ONE change:
// a mux on the scan's write port. It is a SEPARATE module on purpose --
// golden_machine_const is in the routed, board-ready build (cob_build.tcl,
// synth_carrier.tcl) and is not to be edited.
//
// WHY A MUX AND NOT A LOAD:
//   perm_inject_arm.sv (the LABEL-view arm) injects by overriding the tick
//   output in the same cycle:  ov = nxt; if (inj_en) ov[node] = val;
//   Its header records that the alternative -- load, then override -- is what
//   "desynced them". golden_machine_const HAS that alternative sitting in it
//   as load_I, which the capstone already refuses. So: override DURING the
//   scan at idx == inj_node, never after it.
//
// WHY THIS IS CHEAP, which I had backwards for an hour:
//   The scan is in-place -- the file's own comment is "C(q_i) depends only on
//   q_i. Writing slot i does not change slot j." So the injection writes
//   9 words in 1 cycle, which is exactly what the scan already does every
//   cycle. The added logic is a 9-word 2:1 mux. It is not a second write
//   port, not a second memory, not a bus.
//   The input PORT is genuinely wide (8*W+W bits in vs the label arm's 7),
//   but port width is not area here -- the mux is.
//
// ONE-SHOT: inj_armed fires at most once, on the scan whose index equals
//   inj_tick. "perturb -> tick-shift -> recall" wants ONE perturbation and
//   then propagation, not a node pinned every scan.
//
// HAILO 040104Z NOV 26
module golden_machine_inject #(
    parameter int W = 16,
    parameter string INIT = "machine_init.hex"
) (
    input  logic                  clk,
    input  logic                  rst,
    input  logic                  start,
    input  logic [4:0]            nscans,
    output logic                  busy,
    output logic                  done,
    output logic                  ovf,
    // --- the injection port ---------------------------------------------
    input  logic                  inj_en,
    input  logic [6:0]            inj_node,
    input  logic [4:0]            inj_tick,
    input  logic signed [8*W-1:0] inj_q,
    input  logic signed [W-1:0]   inj_s,
    output logic                  inj_fired,
    // --- readout --------------------------------------------------------
    input  logic [6:0]            rd_idx,
    output logic signed [8*W-1:0] rd_q,
    output logic signed [W-1:0]   rd_s,
    output logic [4:0]            scans_done
);
    localparam int DEPTH = 120 * 9;

    logic signed [W-1:0] mem [0:DEPTH-1];
    initial $readmemh(INIT, mem);

    logic [6:0] idx;
    logic [4:0] left;
    logic [1:0] st;
    logic       armed;
    localparam logic [1:0] ST_IDLE = 2'd0;
    localparam logic [1:0] ST_SCAN = 2'd1;
    localparam logic [1:0] ST_GAP  = 2'd2;

    logic signed [8*W-1:0] t_in, t_out;
    logic signed [W-1:0]   ts_in, ts_out;
    logic                  t_ovf;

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

    // ==== THE INJECTION: the whole change, mirroring perm_inject_arm ====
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
            // FSM only. No re-copy of the image here -- same reason as the
            // original: variable-index NBA in a reset for-loop is dropped.
        end else if (start && st == ST_IDLE && nscans != 0) begin
            st         <= ST_SCAN;
            busy       <= 1'b1;
            done       <= 1'b0;
            ovf        <= 1'b0;
            idx        <= '0;
            left       <= nscans;
            scans_done <= '0;
        end else if (st == ST_SCAN) begin
            // DIRECT variable index, NOT the original's 120-iteration
            // for-loop. ⛔ That loop is an ICARUS workaround -- the original
            // file says so: "iverilog drops variable-index NBA". VERILATOR
            // REJECTS the loop form (BLKLOOPINIT: "Delayed assignment to
            // array inside for loops"), and measured: golden_machine_const
            // itself does not lint under Verilator 5.020, and no Verilator
            // obj dir in this repo has it in its hierarchy. So the packet
            // arithmetic engine has only ever been simulated under iverilog
            // and Vivado. Direct indexing is accepted by BOTH Verilator and
            // Vivado; only iverilog needs the loop.
            mem[rbase + 0] <= wr_q[0*W +: W];
            mem[rbase + 1] <= wr_q[1*W +: W];
            mem[rbase + 2] <= wr_q[2*W +: W];
            mem[rbase + 3] <= wr_q[3*W +: W];
            mem[rbase + 4] <= wr_q[4*W +: W];
            mem[rbase + 5] <= wr_q[5*W +: W];
            mem[rbase + 6] <= wr_q[6*W +: W];
            mem[rbase + 7] <= wr_q[7*W +: W];
            mem[rbase + 8] <= wr_s;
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
                    st   <= ST_GAP;
                end
            end else
                idx <= idx + 7'd1;
        end else if (st == ST_GAP) begin
            st <= ST_SCAN;
        end
    end
endmodule
