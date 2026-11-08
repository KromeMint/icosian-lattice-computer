`timescale 1ns/1ps
// ⛔ THE ORACLE IS PARSED FROM THE ARTIFACT: SRC/DST come from plate1's own qmul via the
//   generator, not from anything I typed. M13: a model not parsed from the artifact is a
//   SECOND OPINION, not an oracle.
// ⛔ AND A PLANTED FAULT RUNS FIRST. A testbench that has never failed proves nothing.
module tb_ztick8;
  `include "ztick8_vectors.vh"
  logic signed [2:0] v [0:7];
  logic signed [2:0] o [0:7];
  logic exact;
  ztick8 #(.LW(3)) dut (.v(v), .o(o), .exact(exact));
  int errs = 0, nchk = 0;

  task apply(input int n);
    begin for (int k=0;k<8;k++) v[k] = 3'(SRC[n][k]); #1; end
  endtask

  initial begin
    // ---- 0. PLANTED FAULT: a deliberately wrong expectation MUST be caught.
    begin
      int caught; caught = 0;
      apply(0);
      for (int k=0;k<8;k++) if (o[k] !== 3'(DST[0][k] + 1)) caught = 1;
      if (caught) $display("  ok   PLANTED FAULT: a wrong expectation is detected");
      else begin $display("  FAIL PLANTED FAULT: the checker cannot tell right from wrong"); errs++; end
    end

    // ---- 1. ALL 120 NODES, one tick, against the oracle
    begin
      int bad; bad = 0;
      for (int n=0;n<NV;n++) begin
        apply(n);
        for (int k=0;k<8;k++) begin
          nchk++;
          if (o[k] !== 3'(DST[n][k])) bad++;
        end
        if (!exact) begin $display("  FAIL node %0d: the /2 was NOT exact", n); errs++; end
      end
      if (bad==0) $display("  ok   ONE TICK matches the oracle on all %0d nodes (%0d limb checks)", NV, nchk);
      else begin $display("  FAIL one tick: %0d limb mismatches", bad); errs++; end
    end

    // ---- 2. THIRTY TICKS: C^30 == identity, and C^15 == the antipode. Run in the DUT,
    //         feeding its own output back -- so this tests the datapath over a full
    //         revolution, which is exactly what the retracted module could not do.
    begin
      int bad30, bad15, nx; bad30 = 0; bad15 = 0;
      for (int n=0;n<NV;n++) begin
        logic signed [2:0] cur [0:7];
        for (int k=0;k<8;k++) cur[k] = 3'(SRC[n][k]);
        for (int tk=1; tk<=30; tk++) begin
          for (int k=0;k<8;k++) v[k] = cur[k];
          #1;
          if (!exact) begin $display("  FAIL node %0d tick %0d: /2 not exact", n, tk); errs++; end
          for (int k=0;k<8;k++) cur[k] = o[k];
          if (tk==15) begin
            nx = ANTI[n];
            for (int k=0;k<8;k++) if (cur[k] !== 3'(SRC[nx][k])) bad15++;
          end
        end
        for (int k=0;k<8;k++) if (cur[k] !== 3'(SRC[n][k])) bad30++;
      end
      if (bad30==0) $display("  ok   C^30 == identity on all %0d nodes, in the DUT", NV);
      else begin $display("  FAIL C^30: %0d limb mismatches", bad30); errs++; end
      if (bad15==0) $display("  ok   C^15 == the ANTIPODE on all %0d nodes (the FOLD)", NV);
      else begin $display("  FAIL C^15: %0d limb mismatches", bad15); errs++; end
    end

    // ---- 3. the limbs never leave [-2,2] -- the property the retracted module violated
    begin
      int lo, hi; lo = 0; hi = 0;
      for (int n=0;n<NV;n++) begin
        logic signed [2:0] cur [0:7];
        for (int k=0;k<8;k++) cur[k] = 3'(SRC[n][k]);
        for (int tk=0; tk<30; tk++) begin
          for (int k=0;k<8;k++) v[k] = cur[k];
          #1;
          for (int k=0;k<8;k++) begin
            if (o[k] < lo) lo = o[k];
            if (o[k] > hi) hi = o[k];
            cur[k] = o[k];
          end
        end
      end
      $display("  ok   limb range over 120 nodes x 30 ticks = [%0d, %0d]  (3 bits is enough)", lo, hi);
      if (lo < -2 || hi > 2) begin $display("  FAIL limbs left [-2,2]"); errs++; end
    end

    $display("=== %s (%0d errors) ===", errs==0?"PASS":"FAIL", errs);
    $finish;
  end
endmodule
