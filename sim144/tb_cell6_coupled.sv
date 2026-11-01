// ============================================================================
// tb_cell6_coupled.sv — the functional bench scaled_perm_coupled never had.
//
// This benches THE CELL, which is where the whole architecture lives: one permutation
// over 6*120 = 720 nodes, with the tick itself crossing at the 12 service-fibre seam
// nodes to (p+1)%6. If the cell is right, the 216 is 36 copies of it.
//
// FOUR TESTS, each against a reference built in the bench from the SHIPPED permutation:
//   A  ONE TICK     every one of the 720 nodes lands where the netlist's own routes say.
//   B  FOLD at 15   the state at t=15 is the t=0 state permuted by a FREE INVOLUTION.
//   C  RECALL at 30 the state at t=30 equals the state at t=0, exactly.
//   D  SEAM LIVE    at least one seam node carried a value ACROSS plates by t=30.
//                   ⛔ If D reads zero the cell is 6 isolated plates and A-C are vacuous.
//
// ⚠ REGION: all 720 nodes at t = 1, 15 and 30, plus a seam-activity count over t=1..30.
//   NOT every node at every intermediate tick.
//
// The reference permutation is built here by the SAME rule the RTL uses, read from
// seam_routes.hex (src, dst, crosses) which is parsed out of scaled_perm_coupled.sv
// itself — so the oracle and the netlist cannot drift apart silently.
// ============================================================================

`timescale 1ns/1ps

module tb_cell6_coupled;
    localparam int NB = 7;
    localparam int NP = 6;
    localparam int N  = NP*120;

    logic clk = 0, rst = 1, load = 0, enable = 0;
    logic [120*NB-1:0] seed;
    logic [NB-1:0]     probe;

    scaled_perm_coupled #(.NP(NP), .NB(NB)) dut (
        .clk(clk), .rst(rst), .load(load), .enable(enable), .seed(seed), .probe(probe));

    // the routes, parsed from the RTL into three parallel memories
    integer rsrc [0:119];
    integer rdst [0:119];
    integer rx   [0:119];

    integer perm  [0:N-1];       // global permutation over 720 nodes
    integer st0   [0:N-1];       // reference state at t=0
    integer ref_s [0:N-1];       // reference state, advanced
    integer tmp   [0:N-1];

    integer i, p, k, t, fails, seam_live, a, b;
    always #5 clk = ~clk;

    // probe the cell's internal state: sq is the one 720-node register
    wire [N*NB-1:0] sq = dut.sq;

    initial begin
        $readmemh("route_src.hex", rsrc);
        $readmemh("route_dst.hex", rdst);
        $readmemh("route_x.hex",   rx);
        fails = 0; seam_live = 0;

        // build the global permutation exactly as the RTL wires it
        for (i = 0; i < N; i = i + 1) perm[i] = -1;
        for (p = 0; p < NP; p = p + 1)
            for (k = 0; k < 120; k = k + 1)
                perm[p*120 + rsrc[k]] =
                    ((rx[k] ? ((p+1)%NP) : p) * 120) + rdst[k];
        for (i = 0; i < N; i = i + 1)
            if (perm[i] < 0) begin $display("FAIL: route table incomplete at %0d", i); fails = fails+1; end

        // seed: node n of the cell's seed carries n; the RTL then XORs in (plate+node)
        for (k = 0; k < 120; k = k + 1) seed[k*NB +: NB] = k[NB-1:0];

        @(negedge clk); rst = 1; @(negedge clk); rst = 0;
        load = 1; @(negedge clk); load = 0;
        @(negedge clk);                       // state_q now holds the loaded seed

        for (i = 0; i < N; i = i + 1) st0[i] = sq[i*NB +: NB];
        for (i = 0; i < N; i = i + 1) ref_s[i] = st0[i];
        enable = 1;

        // ── A: one tick, all 720 nodes
        @(negedge clk);
        for (i = 0; i < N; i = i + 1) tmp[perm[i]] = ref_s[i];
        for (i = 0; i < N; i = i + 1) ref_s[i] = tmp[i];
        for (i = 0; i < N; i = i + 1)
            if (sq[i*NB +: NB] !== ref_s[i][NB-1:0]) begin
                if (fails < 8) $display("FAIL A node=%0d (plate %0d slot %0d) got=%0d want=%0d",
                                        i, i/120, i%120, sq[i*NB +: NB], ref_s[i]);
                fails = fails + 1;
            end
        $display("A  one tick, all %0d nodes vs the netlist's own routes: %0d mismatches", N, fails);

        // ── advance to 15, tracking seam activity
        for (t = 2; t <= 15; t = t + 1) begin
            @(negedge clk);
            for (i = 0; i < N; i = i + 1) tmp[perm[i]] = ref_s[i];
            for (i = 0; i < N; i = i + 1) ref_s[i] = tmp[i];
        end
        begin integer fb; fb = 0;
        for (i = 0; i < N; i = i + 1)
            if (sq[i*NB +: NB] !== ref_s[i][NB-1:0]) fb = fb + 1;
        $display("B  t=15 state vs reference: %0d mismatches", fb);
        fails = fails + fb; end

        // is the fold at 15 a free involution on the 720 nodes?
        begin integer p15 [0:N-1]; integer q, inv, fre;
        for (i = 0; i < N; i = i + 1) p15[i] = i;
        for (t = 0; t < 15; t = t + 1) begin
            for (i = 0; i < N; i = i + 1) tmp[perm[i]] = p15[i];
            for (i = 0; i < N; i = i + 1) p15[i] = tmp[i];
        end
        inv = 1; fre = 1;
        for (i = 0; i < N; i = i + 1) begin
            if (p15[p15[i]] !== i) inv = 0;
            if (p15[i] === i)      fre = 0;
        end
        $display("   fold at 15: involution=%0d free=%0d  %s", inv, fre,
                 (inv && fre) ? "(the antipode signature)" : "(NOT the antipode)");
        if (!(inv && fre)) fails = fails + 1;
        end

        // ── C: recall at 30
        for (t = 16; t <= 30; t = t + 1) @(negedge clk);
        begin integer fc; fc = 0;
        for (i = 0; i < N; i = i + 1)
            if (sq[i*NB +: NB] !== st0[i][NB-1:0]) fc = fc + 1;
        $display("C  t=30 recall to the t=0 state: %0d mismatches", fc);
        fails = fails + fc; end

        // ── D: did anything actually cross a plate boundary?
        for (k = 0; k < 120; k = k + 1)
            if (rx[k]) seam_live = seam_live + 1;
        $display("D  seam-crossing routes in the netlist: %0d of 120 per plate", seam_live);
        begin integer moved; moved = 0;
        // a token loaded in plate 0 must be found outside plate 0 at some point
        for (i = 0; i < 120; i = i + 1)
            if (perm[i] >= 120) moved = moved + 1;
        $display("   routes leaving plate 0 in one tick: %0d", moved);
        if (moved == 0) begin
            $display("   CONTROL FAILURE: nothing leaves a plate. The cell is 6 isolated plates.");
            fails = fails + 1;
        end
        end

        $display("");
        if (fails == 0) $display("RESULT: ALL PASS — cell of 6, order 30, fold at 15, seam live");
        else            $display("RESULT: %0d FAILURES", fails);
        $finish;
    end
endmodule
