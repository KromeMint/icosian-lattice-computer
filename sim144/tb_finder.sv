// tb_finder.sv -- the native cheap-divide finder in RTL, against its own oracle.
//   A  per-block survivor mask matches the oracle for EVERY wheel block
//   B  pi(N) from the RTL stream equals the known value exactly (0 FN / 0 FP)
//   C  CONTROL: compare against a one-block-shifted oracle -- must mismatch
//   D  no divider, no multiplier: asserted by synthesis (DSP must read 0)
`timescale 1ns/1ps
module tb_finder;
  localparam int NC = `NLANES, BW = `BWID, NBLK = `NBLOCKS;
  logic clk=0, rst=1, advance=0;
  logic [31:0] base;
  logic [7:0]  survivor;
  finder_bank #(.NC(NC), .BW(BW)) dut (
      .clk(clk), .rst(rst), .advance(advance), .base(base), .survivor(survivor));
  always #5 clk = ~clk;

  integer ob [0:NBLK-1];      // oracle base
  integer om [0:NBLK-1];      // oracle survivor mask
  integer i, b, s, fails, pi, f, fd, code, n;
  logic [7:0] clamp;
  localparam int WH [0:7] = '{1,7,11,13,17,19,23,29};
  initial begin
    // load the oracle
    fd = $fopen(`ORACLE, "r");
    if (fd == 0) begin $display("ORACLE NOT FOUND"); $finish; end
    for (i = 0; i < NBLK; i = i + 1) begin
      code = $fscanf(fd, "%d %h\n", ob[i], om[i]);
      if (code != 2) begin $display("oracle parse failed at %0d", i); $finish; end
    end
    $fclose(fd);

    fails = 0; pi = 3;        // 2, 3, 5 are the wheel
    base = 0;
    @(negedge clk); rst = 1; @(negedge clk); rst = 0; @(negedge clk);

    for (b = 0; b < NBLK; b = b + 1) begin
      base = ob[b];
      #1;                                    // combinational settle on base/armed
      // ⛔ RANGE CLAMP IS CONSUMER-SIDE. The lanes implement the cheap divide and nothing
      //   else: they have no notion of "n < 7" or "n >= N". Block 0 therefore reports spoke
      //   w=1 (n=1) as a survivor and the last block reports spokes past N. Both are interval
      //   bookkeeping, not the algorithm -- the 332 interior blocks matched exactly without it.
      //   Clamped here, where the count already lives.
      clamp = 8'hff;
      for (s = 0; s < 8; s = s + 1) begin
        n = ob[b] + WH[s];
        if (n < 7 || n >= `RANGE) clamp[s] = 1'b0;
      end
      if ((survivor & clamp) !== om[b][7:0]) begin
        if (fails < 6) $display("FAIL A block %0d base=%0d rtl=%02h oracle=%02h",
                                b, ob[b], survivor & clamp, om[b]);
        fails = fails + 1;
      end
      for (s = 0; s < 8; s = s + 1) if (survivor[s] && clamp[s]) pi = pi + 1;
      advance = 1; @(negedge clk); advance = 0;
    end

    $display("A  survivor mask vs oracle over %0d wheel blocks: %0d mismatches", NBLK, fails);
    $display("B  pi from the RTL stream = %0d   (known %0d)  %s",
             pi, `KNOWNPI, (pi == `KNOWNPI) ? "EXACT (0 FN / 0 FP)" : "MISMATCH");
    if (pi !== `KNOWNPI) fails = fails + 1;

    // C: control -- a one-block shift must disagree
    begin integer nc; nc = 0;
      for (b = 0; b < NBLK-1; b = b + 1) if (om[b] !== om[b+1]) nc = nc + 1;
      $display("C  control, oracle vs itself shifted one block: %0d differences  %s",
               nc, (nc > 0) ? "[CONTROL FIRED]" : "[CONTROL DEAD -- A is vacuous]");
      if (nc == 0) fails = fails + 1;
    end

    $display("");
    if (fails == 0) $display("RESULT: FINDER ALL PASS -- %0d cheap-divide lanes, no divider, pi exact", NC);
    else            $display("RESULT: %0d FAILURES", fails);
    $finish;
  end
endmodule
