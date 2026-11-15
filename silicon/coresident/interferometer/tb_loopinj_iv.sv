// Functional check of the LOOP-FORM injection arm under ICARUS -- the only
// simulator that accepts the 120-iteration constant-index write. Verilator
// rejects it (BLKLOOPINIT), so "it is logically identical to the direct form"
// would be an argument, not a measurement. This is the measurement.
//
// Clean arm vs injected arm, same init image. Scan all 120 nodes at rest and
// count how many differ. PREDICTION, in prose: exactly 1 (node 37), because
// the scan is in-place -- the same result the direct form gave under Verilator.
`timescale 1ns/1ps
module tb_loopinj_iv;
    localparam integer W = 16;
    reg clk = 0, rst = 1, start = 0;
    reg [4:0] nscans = 5'd10;
    reg inj_en = 0;
    reg [6:0] inj_node = 7'd37;
    reg [4:0] inj_tick = 5'd0;
    reg signed [8*W-1:0] inj_q;
    reg signed [W-1:0]   inj_s;
    reg [6:0] rd = 0;

    wire cb, cd, co, cf2, pb, pd, po, pf2;
    wire signed [8*W-1:0] cq, pq;
    wire signed [W-1:0]   cs, ps;
    wire [4:0] csd, psd;

    golden_machine_inject_loop #(.W(W)) u_clean (
        .clk(clk),.rst(rst),.load_I(1'b0),.start(start),.nscans(nscans),
        .busy(cb),.done(cd),.ovf(co),
        .inj_en(1'b0),.inj_node(7'd0),.inj_tick(5'd0),.inj_q({8*W{1'b0}}),
        .inj_s({W{1'b0}}),.inj_fired(cf2),
        .rd_idx(rd),.rd_q(cq),.rd_s(cs),.scans_done(csd));

    golden_machine_inject_loop #(.W(W)) u_inj (
        .clk(clk),.rst(rst),.load_I(1'b0),.start(start),.nscans(nscans),
        .busy(pb),.done(pd),.ovf(po),
        .inj_en(inj_en),.inj_node(inj_node),.inj_tick(inj_tick),.inj_q(inj_q),
        .inj_s(inj_s),.inj_fired(pf2),
        .rd_idx(rd),.rd_q(pq),.rd_s(ps),.scans_done(psd));

    always #5 clk = ~clk;

    integer k, ndiff, first, cyc;
    initial begin
        for (k = 0; k < 8; k = k + 1) inj_q[k*W +: W] = 16'sd7;
        inj_s = 16'sd3;
        repeat (4) @(posedge clk);
        rst = 0; inj_en = 1;
        if ($value$plusargs("en=%d", k)) inj_en = k[0];
        @(posedge clk);
        start = 1; @(posedge clk); start = 0;
        cyc = 0;
        while (!(cd && pd) && cyc < 4000) begin @(posedge clk); cyc = cyc + 1; end
        $display("cycles_to_done  %0d", cyc);
        $display("inj_fired       %0d", pf2);
        $display("ovf  clean %0d  inj %0d", co, po);
        ndiff = 0; first = -1;
        for (k = 0; k < 120; k = k + 1) begin
            rd = k[6:0];
            #1;
            if (cq !== pq || cs !== ps) begin
                ndiff = ndiff + 1;
                if (first < 0) first = k;
            end
        end
        $display("diff_nodes      %0d", ndiff);
        $display("first_node      %0d", first);
        $finish;
    end
endmodule
