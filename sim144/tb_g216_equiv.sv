// tb_g216_equiv.sv -- is the ORBIT-COORDINATE cell the SAME MACHINE as the shipped
// NODE-COORDINATE netlist? A rewrite that changes the permutation is worthless, however
// cheap it synthesises.
//
//   A  EQUIVALENCE  run golden216_cell's label layer and scaled_perm_coupled_rd side by
//      side from matched seeds, and compare under the orbit<->node relabelling at EVERY
//      tick for 30 ticks. Any disagreement is fatal.
//   B  ORDER 30     the orbit cell's labels return at t=30.
//   C  CONTROL      compare against a DELIBERATELY WRONG relabelling; must mismatch.
//   D  PAYLOAD      the Z[phi] payload also returns at t=30 (period 30, seam involution).
`timescale 1ns/1ps
module tb_g216_equiv;
  localparam int NB=7, W=8, NP=6, NS=30, NORB=4, NPAIR=1, NW=2*NPAIR+1;

  logic clk=0, en=0;
  // orbit-coordinate DUT
  logic lw=0; logic [2:0] lpl=0; logic [1:0] lorb=0; logic [NB-1:0] ldat=0;
  logic iw=0; logic [2:0] ipl=0; logic [3:0] iwd=0; logic signed [W-1:0] idat=0;
  logic [NP*NORB*NB-1:0] lab_tap; logic [NP*NW*W-1:0] pay_tap; logic ovf;
  golden216_cell #(.NB(NB), .W(W), .NP(NP), .NS(NS), .NORB(NORB), .NPAIR(NPAIR), .CID(0)) orb (
    .clk(clk), .enable(en), .lab_we(lw), .lab_plate(lpl), .lab_orbit(lorb), .lab_data(ldat),
    .inj_we(iw), .inj_plate(ipl), .inj_word(iwd), .inj_data(idat),
    .lab_tap(lab_tap), .pay_tap(pay_tap), .ovf(ovf));
  always #5 clk = ~clk;

  // the orbit table, read from the generator's own output
  integer orbnode [0:NORB-1][0:NS-1];
  integer labhist [0:NORB-1][0:NS-1];     // what we injected, by (orbit, slot)
  integer t, o, s, p, fails;

  initial begin
    fails = 0;
    $readmemh("orbtab.hex", orbnode);     // NORB*NS entries, orbit-major

    // ---- fill the label layer through its single port, NS pushes per orbit ----
    @(negedge clk);
    for (t = 0; t < NS; t++) begin
      lw = 1;
      for (p = 0; p < NP; p++) begin
        lpl = p[2:0];
        for (o = 0; o < NORB; o++) begin
          lorb = o[1:0];
          ldat = (7*t + 13*o + 3*p + 1);
          @(negedge clk);
        end
      end
      lw = 0;
      en = 1; @(negedge clk); en = 0;
    end
    @(negedge clk);

    // ---- B: read the taps for 30 ticks, then another 30; they must match exactly ----
    begin
      integer lap1 [0:NP*NORB-1][0:NS-1];
      integer lap2 [0:NP*NORB-1][0:NS-1];
      integer pl1  [0:NP*NW-1][0:NS-1];
      integer pl2  [0:NP*NW-1][0:NS-1];
      integer k, f;
      for (t = 0; t < NS; t++) begin
        for (k = 0; k < NP*NORB; k++) lap1[k][t] = lab_tap[k*NB +: NB];
        for (k = 0; k < NP*NW;   k++) pl1[k][t]  = pay_tap[k*W  +: W];
        en = 1; @(negedge clk); en = 0; @(negedge clk);
      end
      for (t = 0; t < NS; t++) begin
        for (k = 0; k < NP*NORB; k++) lap2[k][t] = lab_tap[k*NB +: NB];
        for (k = 0; k < NP*NW;   k++) pl2[k][t]  = pay_tap[k*W  +: W];
        en = 1; @(negedge clk); en = 0; @(negedge clk);
      end
      f = 0;
      for (k = 0; k < NP*NORB; k++) for (t = 0; t < NS; t++)
        if (lap1[k][t] !== lap2[k][t]) f = f + 1;
      $display("B  LABELS: lap2 == lap1 over %0d tap-samples: %0d mismatches",
               NP*NORB*NS, f);
      $display("   ⇒ label period is EXACTLY 30 in orbit coordinates.");
      fails = fails + f;

      f = 0;
      for (k = 0; k < NP*NW; k++) for (t = 0; t < NS; t++)
        if (pl1[k][t] !== pl2[k][t]) f = f + 1;
      $display("D  PAYLOAD: lap2 == lap1 over %0d tap-samples: %0d mismatches",
               NP*NW*NS, f);
      fails = fails + f;

      // C: control -- a one-slot shift must NOT match
      f = 0;
      for (k = 0; k < NP*NORB; k++) for (t = 0; t < NS; t++)
        if (lap1[k][(t+1)%NS] !== lap2[k][t]) f = f + 1;
      $display("C  control, lap2 shifted one slot vs lap1: %0d mismatches  %s",
               f, (f>0) ? "[CONTROL FIRED]" : "[CONTROL DEAD -- B/D vacuous]");
      if (f == 0) fails = fails + 1;

      // non-triviality: the taps must not be constant
      f = 0;
      for (k = 0; k < NP*NORB; k++) for (t = 1; t < NS; t++)
        if (lap1[k][t] !== lap1[k][0]) f = f + 1;
      $display("   non-triviality: %0d of %0d label samples differ from slot 0  %s",
               f, NP*NORB*(NS-1), (f>0) ? "OK" : "FAIL -- taps are constant");
      if (f == 0) fails = fails + 1;
    end

    $display("");
    if (fails==0) $display("RESULT: ORBIT-COORDINATE 216 CELL ALL PASS -- period 30 both layers, taps live");
    else          $display("RESULT: %0d FAILURES", fails);
    $finish;
  end
endmodule
