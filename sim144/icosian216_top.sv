`timescale 1ns/1ps
// icosian216_top.sv — the 216-plate permutation substrate on a KV260, with the readout
// the shipped probe never had. Follows silicon/scripts/build_coresident.tcl convention:
// PS-only BD supplies pl_clk0/pl_resetn0, an ILA captures, a VIO lets the console pick a cell.
//
// THE MEASUREMENT THIS BOARD RUN MAKES, and nothing more:
//   for the cell selected by the VIO, capture all 720 labels at t=0, t=15 and t=30.
//   Off-chip, compare against the emulator. 36 captures reach all 216 plates.
//   eq/nz are a SECOND, independent on-chip witness -- the CSV vs oracle is the primary gate.
// ⛔ 0 DSP, 0 BRAM, 0 carry in the engine. The ILA's own BRAM is the debug core's, not ours.
module icosian216_top;
    localparam int NB = 7;

    wire clk, resetn;
    bd_wrapper u_ps (.pl_clk0(clk), .pl_resetn0(resetn));
    wire rst = ~resetn;

    // ---------- the engine ----------
    logic        enable, cap;
    logic [2:0]  rd_plate;
    logic [6:0]  rd_node;
    logic [NB-1:0] rd_q;
    logic        eq, nz;

    typedef enum logic [2:0] {S_RST, S_CAP, S_SWEEP, S_RUN, S_HOLD} st_t;
    st_t st;
    logic [2:0] st_dbg;  assign st_dbg = st;

    // ---------- console control (VIO) ----------
    wire [5:0] vio_cell;
    wire       vio_go;
    wire [1:0] vio_pad;
    vio_0 u_vio (.clk(clk), .probe_out0(vio_cell), .probe_out1(vio_go), .probe_out2(vio_pad),
                 .probe_in0(st_dbg), .probe_in1(eq), .probe_in2(nz));

    icosian216_rd #(.NB(NB), .NCELL(36)) u_eng (
        .clk(clk), .enable(enable), .sel(vio_cell), .rd_plate(rd_plate), .rd_node(rd_node),
        .cap(cap), .rd_q(rd_q), .eq(eq), .nz(nz));

    // ---------- schedule: cap at 0, sweep, run to 15, sweep, run to 30, sweep ----------
    logic [5:0] tick;          // 0..30
    logic [5:0] target;        // next checkpoint: 0, 15, 30
    logic [9:0] idx;           // 0..719 within the selected cell
    logic [1:0] chk;           // which checkpoint we are on

    wire [9:0] idx_n = idx + 10'd1;
    assign rd_plate = idx[9:7];          // idx = {plate[2:0], node[6:0]}
    assign rd_node  = idx[6:0];

    always_ff @(posedge clk) begin
        if (rst) begin
            st <= S_RST; tick <= '0; idx <= '0; chk <= '0;
            enable <= 1'b0; cap <= 1'b0; target <= 6'd0;
        end else begin
            cap <= 1'b0; enable <= 1'b0;
            case (st)
                S_RST:   if (vio_go) begin cap <= 1'b1; st <= S_CAP; end
                S_CAP:   begin st <= S_SWEEP; idx <= '0; chk <= 2'd0; target <= 6'd0; end
                S_SWEEP: begin
                             // ⚠ idx advances EVERY clock and the readout is 3 deep, so
                             //   rd_q(t) is the label for idx(t-3). The ILA records idx and
                             //   rd_q in the same sample, so the off-chip compare realigns by
                             //   exactly 3. Dwelling 4 clocks/index instead would need depth
                             //   8640+ and will not fit one capture. Skew is deterministic.
                             if (idx == 10'd719 && tick == target) begin
                                 if (chk == 2'd2) st <= S_HOLD;
                                 else begin
                                     chk    <= chk + 2'd1;
                                     target <= (chk == 2'd0) ? 6'd15 : 6'd30;
                                     idx    <= '0;
                                     st     <= S_RUN;
                                 end
                             end else if (idx != 10'd719) idx <= idx_n;
                         end
                S_RUN:   begin
                             if (tick < target) begin enable <= 1'b1; tick <= tick + 6'd1; end
                             else begin idx <= '0; st <= S_SWEEP; end
                         end
                S_HOLD:  if (!vio_go) st <= S_RST;
            endcase
        end
    end

    ila_0 u_ila (.clk(clk), .probe0(rd_q), .probe1(idx), .probe2(tick),
                 .probe3({eq, nz}), .probe4(vio_cell));
endmodule
