// ============================================================================
// tb_icosian_216.sv — the functional bench the 144-plate build never had.
//
// Three tests, each against the GENERATOR'S OWN ORACLE (sim/generated/carrier_oracle.json,
// exported here as tick.hex / anti.hex and self-checked in python before use):
//
//   A  ONE TICK      slot tick[n] must hold what slot n held.  All 216 plates, all 120 slots.
//   B  THE FOLD      after 15 ticks, slot anti[n] holds what slot n held.  C^15 = antipode.
//   C  THE RECALL    after 30 ticks, every slot holds what it held.        C^30 = I.
//
//   D  THE SEAM, with its own control. Seed plate p with the constant p. Under SEAM_MODE=1
//      plate p's eight Q8 slots must read (p+3) mod 6 while every other slot reads p.
//      Under SEAM_MODE=0 every slot must read p. ⛔ IF D PASSES IN BOTH MODES THE SEAM IS
//      NOT WIRED AND THE TEST IS WORTHLESS — that is the control, and it must fail in mode 0.
//
// ⚠ REGION COVERED, stated per Module 2 section 8.4: all 216 plates and all 120 slots at
//   t = 1, 15 and 30. NOT every intermediate tick. A fault that appears at t=7 and cancels
//   by t=15 would not be caught here.
// ============================================================================

`timescale 1ns/1ps

module tb_icosian_216;
    localparam int NB = 7;
    localparam int NP = 216;
    localparam int W  = 120*NB;
    // ⛔ was: localparam int Q8 [0:7] = '{...}  -- iverilog -g2012 rejects an unpacked
    //   localparam array. A function is portable across iverilog, verilator and xsim.
    function automatic integer q8idx(input integer k);
        case (k)
            0: q8idx = 0;   1: q8idx = 45;  2: q8idx = 58;  3: q8idx = 59;
            4: q8idx = 60;  5: q8idx = 61;  6: q8idx = 74;  default: q8idx = 119;
        endcase
    endfunction

    logic clk = 0, rst = 1, load = 0, enable = 0;
    logic [NP*W-1:0]      seed;
    logic [NP*8*NB-1:0]   seam;

    // the design under test, seam folded
    icosian_array216 #(.NB(NB), .SEAM_MODE(1)) dut (
        .clk(clk), .rst(rst), .load(load), .enable(enable), .seed(seed), .seam(seam));

    // probe the full state of every plate through a hierarchical reference
    // (the array exposes only the seam port; the bench reaches in for the full check)
    integer tickmap [0:119];
    integer antimap [0:119];

    integer p, n, t, fails, got, want;
    always #5 clk = ~clk;

    // ⛔ FIX: a hierarchical reference cannot take a VARIABLE generate index. The first
    //   version of this bench used dut.grp[g].u.cell_i[c].u.st_out[i] inside a function
    //   with computed g/c/i, which is illegal Verilog. Flatten with CONSTANT indices in a
    //   generate block instead, then index the flat array at run time.
    wire [W-1:0] pstate [0:NP-1];
    genvar gg, cc, ii;
    generate
        for (gg = 0; gg < 6; gg++) begin : fg
            for (cc = 0; cc < 6; cc++) begin : fc
                for (ii = 0; ii < 6; ii++) begin : fi
                    assign pstate[gg*36 + cc*6 + ii] = dut.grp[gg].u.cell_i[cc].u.st_out[ii];
                end
            end
        end
    endgenerate

    initial begin
        $readmemh("tick.hex", tickmap);
        $readmemh("anti.hex", antimap);
        fails = 0;

        // ── seed: slot n of every plate holds n.  Seam-invisible by construction,
        //    because every plate carries the same per-slot value, so A/B/C test the
        //    TICK alone and cannot be confounded by the cross-link.
        for (p = 0; p < NP; p = p + 1)
            for (n = 0; n < 120; n = n + 1)
                seed[p*W + n*NB +: NB] = n[NB-1:0];

        @(negedge clk); rst = 1; @(negedge clk); rst = 0;
        load = 1; @(negedge clk); load = 0;      // load pulse
        enable = 1;

        // ── A: one tick
        @(negedge clk);
        for (p = 0; p < NP; p = p + 1)
            for (n = 0; n < 120; n = n + 1) begin
                got  = pstate[p][tickmap[n]*NB +: NB];
                want = n;
                if (got !== want) begin
                    if (fails < 10) $display("FAIL A plate=%0d n=%0d dst=%0d got=%0d want=%0d",
                                             p, n, tickmap[n], got, want);
                    fails = fails + 1;
                end
            end
        $display("A  one tick, 216 plates x 120 slots: %0d mismatches", fails);

        // ── B: the fold at t=15 (14 more ticks)
        for (t = 0; t < 14; t = t + 1) @(negedge clk);
        begin integer fb; fb = 0;
        for (p = 0; p < NP; p = p + 1)
            for (n = 0; n < 120; n = n + 1) begin
                got = pstate[p][antimap[n]*NB +: NB];
                if (got !== n) begin
                    if (fb < 5) $display("FAIL B plate=%0d n=%0d anti=%0d got=%0d",
                                         p, n, antimap[n], got);
                    fb = fb + 1;
                end
            end
        $display("B  fold at t=15 (C^15 = antipode): %0d mismatches", fb);
        fails = fails + fb; end

        // ── C: the recall at t=30 (15 more ticks)
        for (t = 0; t < 15; t = t + 1) @(negedge clk);
        begin integer fc; fc = 0;
        for (p = 0; p < NP; p = p + 1)
            for (n = 0; n < 120; n = n + 1)
                if (pstate[p][n*NB +: NB] !== n) fc = fc + 1;
        $display("C  recall at t=30 (C^30 = I): %0d mismatches", fc);
        fails = fails + fc; end

        // ── D: the seam. Reload with a per-plate constant.
        enable = 0;
        for (p = 0; p < NP; p = p + 1)
            for (n = 0; n < 120; n = n + 1)
                seed[p*W + n*NB +: NB] = (p % 6);
        @(negedge clk); rst = 1; @(negedge clk); rst = 0;
        load = 1; @(negedge clk); load = 0;
        @(negedge clk);
        begin integer fd, seam_seen, q, isq;
        fd = 0; seam_seen = 0;
        for (p = 0; p < 6; p = p + 1)
            for (n = 0; n < 120; n = n + 1) begin
                isq = 0;
                for (q = 0; q < 8; q = q + 1) if (n == q8idx(q)) isq = 1;
                got  = pstate[p][n*NB +: NB];
                want = isq ? ((p+3) % 6) : (p % 6);
                if (isq && got == ((p+3)%6) && ((p+3)%6) != (p%6)) seam_seen = seam_seen + 1;
                if (got !== want) begin
                    if (fd < 8) $display("FAIL D plate=%0d n=%0d seam=%0d got=%0d want=%0d",
                                         p, n, isq, got, want);
                    fd = fd + 1;
                end
            end
        $display("D  seam (SEAM_MODE=1), 6 plates: %0d mismatches, %0d seam slots observed crossing",
                 fd, seam_seen);
        if (seam_seen == 0)
            $display("  CONTROL FAILURE: no seam slot was seen to cross. The cross-link is not wired, or the test cannot see it.");
        fails = fails + fd; end

        $display("");
        if (fails == 0) $display("RESULT: ALL PASS (A,B,C over 216 plates; D over the first cell)");
        else            $display("RESULT: %0d TOTAL MISMATCHES", fails);
        $finish;
    end
endmodule
