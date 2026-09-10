`timescale 1ns/1ps
// scan-15 silicon harness top. PS (via bd_wrapper) supplies clk + active-low reset.
// The machine's 120x9 file inits to the carrier vertices ($readmemh in golden_machine,
// baked into the bitstream). FSM auto-runs 15 ticks (C^15 = -I) then sweeps rd_idx so
// the ILA captures node i = -vertex_i. No VIO, no PS software.
module scan15_top_simd;
    localparam int W = 16;

    wire clk, resetn;
    bd_wrapper u_ps (.pl_clk0(clk), .pl_resetn0(resetn));
    wire rst = ~resetn;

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

    typedef enum logic [1:0] {S_WAIT, S_GO, S_RUN, S_SWEEP} st_t;
    st_t st;
    logic [7:0] wct;

    always_ff @(posedge clk) begin
        if (rst) begin
            st <= S_WAIT; start <= 1'b0; load_I <= 1'b0;
            nscans <= 5'd15; rd_idx <= 7'd0; wct <= 8'd0;
        end else begin
            start <= 1'b0;
            case (st)
                S_WAIT:  begin wct <= wct + 8'd1; if (wct == 8'd20) st <= S_GO; end
                S_GO:    if (!busy) begin start <= 1'b1; st <= S_RUN; end
                S_RUN:   if (done) st <= S_SWEEP;
                S_SWEEP: rd_idx <= (rd_idx == 7'd119) ? 7'd0 : rd_idx + 7'd1;
            endcase
        end
    end

    ila_0 u_ila (.clk(clk), .probe0(rd_q), .probe1(rd_s));
endmodule
