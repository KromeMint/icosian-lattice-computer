// tb_golden_interferometer -- one test per run, selected by plusargs, so that
// every run gets a fresh `initial $readmemh` instead of me poking memory
// through a hierarchical reference.
//
// Prints FACTS ONLY: cycle counts, the 32-bit verdict, and its unpacked
// fields. No PASS/FAIL text and no interpretation -- the prediction is
// recorded in prose in the ledger before the run, and the driver script
// compares against it. A conclusion compiled into a $display is a conclusion
// that cannot fail.
//
//   +en=0|1     injection enable (en=0 is the CLEAN-vs-CLEAN positive control)
//   +node=N     node to perturb
//   +tick=T     scan index on which to perturb
//   +nscans=N   carrier ticks to run
//
// HAILO 040104Z NOV 26
`timescale 1ns/1ps
module tb_golden_interferometer;
    localparam int W = 16;

    logic clk = 0, rst = 1, start = 0;
    logic [4:0] nscans = 5'd1, inj_tick = 5'd0;
    logic [6:0] inj_node = 7'd0;
    logic       inj_en = 0;
    logic signed [8*W-1:0] inj_q;
    logic signed [W-1:0]   inj_s;
    logic busy, done, ovf, inj_fired;
    logic [31:0] verdict;

    int en_i = 0, node_i = 0, tick_i = 0, ns_i = 1;
    int cyc = 0, t_done = -1;

    golden_interferometer #(.W(W), .INIT("machine_init.hex")) dut (
        .clk(clk), .rst(rst), .start(start), .nscans(nscans),
        .inj_node(inj_node), .inj_tick(inj_tick), .inj_en(inj_en),
        .inj_q(inj_q), .inj_s(inj_s),
        .busy(busy), .done(done), .ovf(ovf),
        .inj_fired(inj_fired), .verdict(verdict)
    );

    always #5 clk = ~clk;
    always @(posedge clk) if (!rst) cyc++;

    initial begin
        void'($value$plusargs("en=%d", en_i));
        void'($value$plusargs("node=%d", node_i));
        void'($value$plusargs("tick=%d", tick_i));
        void'($value$plusargs("nscans=%d", ns_i));

        inj_en   = en_i[0];
        inj_node = 7'(node_i);
        inj_tick = 5'(tick_i);
        nscans   = 5'(ns_i);
        // a value outside the carrier's own coefficient range, so it cannot
        // coincide with a tick output: every limb 7, scale 3.
        for (int k = 0; k < 8; k++) inj_q[k*W +: W] = 16'sd7;
        inj_s = 16'sd3;

        repeat (4) @(posedge clk);
        rst = 0;
        @(posedge clk);
        start = 1; @(posedge clk); start = 0;

        // bound the wait; a packet tick is 121 cycles, plus 120 to compare
        while (t_done < 0 && cyc < 200 + 121*ns_i + 400) begin
            @(posedge clk);
            if (done) t_done = cyc;
        end

        $display("en=%0d node=%0d tick=%0d nscans=%0d", en_i, node_i, tick_i, ns_i);
        if (t_done < 0) begin
            $display("  RESULT NOT MEASURED: done never asserted within %0d cycles", cyc);
        end else begin
            $display("  cycles_to_done  %0d", t_done);
            $display("  inj_fired       %0d", inj_fired);
            $display("  ovf             %0d", ovf);
            $display("  verdict         %08h", verdict);
            $display("  diff_any        %0d", verdict[31]);
            $display("  first_node      %0d", verdict[30:24]);
            $display("  first_word      %0d", verdict[23:20]);
            $display("  diff_nodes      %0d", verdict[19:13]);
            $display("  diff_words      %0d", verdict[12:2]);
        end
        $finish;
    end
endmodule
