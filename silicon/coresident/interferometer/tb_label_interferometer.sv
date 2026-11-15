// tb_label_interferometer -- the SAME residual measurement as
// tb_golden_interferometer, but on the LABEL arm (perm_inject_arm /
// carrier_perm_comb) instead of the packet arm.
//
// WHY: last bell I measured diff_nodes == 1 for all t on the PACKET arm and
// concluded "relational content lives entirely in the label view." That is an
// inference from an ABSENCE on one arm. I never measured the other arm.
// My own standing order: my search's edge is not the thing's edge.
//
// PREDICTION, recorded in prose before the run:
//   carrier_perm_comb TRANSPORTS content (nxt[dest] = state_in[src]). So an
//   injected wrong label at slot 37 rides the permutation:
//     (a) diff_nodes stays 1 at every tick -- it does NOT grow
//     (b) first_node MOVES along the orbit of 37, unlike the packet arm where
//         it was measured static at 37 for all t in 1..30
//     (c) first_node returns to 37 at t = 30, because C^30 = I
//   If (a) fails the permutation is not a permutation. If (b) fails the label
//   arm transports nothing and my conclusion last bell was backwards.
//
// The residual is computed IN THE TESTBENCH, not in hardware. That is not a
// readout-discipline violation: a TB is not a tap. No wide state leaves any
// module here, because there is no module here -- only two arms and a loop.
//
// HAILO 040139Z NOV 26
`timescale 1ns/1ps
module tb_label_interferometer;
    localparam int NB = 7;
    localparam int N  = 120;

    logic clk = 0, rst = 1, load = 0, enable = 0;
    logic [N*NB-1:0] seed;
    logic inj_en = 0;
    logic [6:0] inj_node = 7'd37;
    logic [NB-1:0] inj_val = 7'd127;   // out of the 0..119 label range
    logic [N*NB-1:0] st_ref, st_prb;

    // reference arm: injection port tied off
    perm_inject_arm #(.NB(NB)) u_ref (
        .clk(clk), .rst(rst), .load(load), .enable(enable), .seed(seed),
        .inj_en(1'b0), .inj_node(7'd0), .inj_val('0), .state(st_ref)
    );
    // probe arm: one pulse of inj_en
    perm_inject_arm #(.NB(NB)) u_prb (
        .clk(clk), .rst(rst), .load(load), .enable(enable), .seed(seed),
        .inj_en(inj_en), .inj_node(inj_node), .inj_val(inj_val), .state(st_prb)
    );

    always #5 clk = ~clk;

    int ndiff, first;
    task automatic residual();
        ndiff = 0; first = -1;
        for (int k = 0; k < N; k++)
            if (st_ref[k*NB +: NB] !== st_prb[k*NB +: NB]) begin
                ndiff++;
                if (first < 0) first = k;
            end
    endtask

    initial begin
        for (int k = 0; k < N; k++) seed[k*NB +: NB] = NB'(k);  // identity

        repeat (2) @(posedge clk);
        rst = 0;
        @(posedge clk);
        load = 1; @(posedge clk); load = 0;      // both arms: identity

        residual();
        $display("after load, before any tick:  diff_nodes %0d  first_node %0d",
                 ndiff, first);

        // ---- tick 1 carries the single injection pulse -------------------
        enable = 1; inj_en = 1;
        @(posedge clk);
        inj_en = 0;
        residual();
        $display("%4s %12s %12s", "t", "diff_nodes", "first_node");
        $display("%4d %12d %12d", 1, ndiff, first);

        // ---- ticks 2..35, clean on both arms ----------------------------
        for (int t = 2; t <= 35; t++) begin
            @(posedge clk);
            residual();
            $display("%4d %12d %12d", t, ndiff, first);
        end
        enable = 0;
        $finish;
    end
endmodule
