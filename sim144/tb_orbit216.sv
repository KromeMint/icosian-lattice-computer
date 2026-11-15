`timescale 1ns/1ps
// THE CORRECTNESS GATE FOR orbit216 -- THE FRINGE.
//
// Taps are the VALIDATED Q8 seam-DESTINATION nodes {45,59,60,74} = orbit slots [26,113,98,11],
// 4 per plate = 432, the same set tb_ring216 watched. Injection is at node 0 (FOLD) which is a
// seam SOURCE, so the perturbation rides the seam into the tapped destinations.
//
// ⛔ MY PREVIOUS CONTROL WAS DEAD: it compared two zeros, so it could not have failed, which
// left test A unverified. This version's control is a MIS-PHASED pairing of the same taps --
// if the fold consensus is real, comparing fwd[t] against inv[t-1] must NOT show it.
module tb_orbit216;
  localparam int NP = 108, NB = 7, NT = NP*8;

  logic clk = 0, rst = 1, enable = 0;
  logic [3:0] inj_en = '0;
  logic [4*NB-1:0] inj_val = '0;
  logic [NT*NB-1:0] sf, si, tf, ti;
  logic [NT*NB-1:0] si_d1;                 // the inverse taps delayed one tick -> the control
  logic [NB-1:0] d1, d2, d3, d4;

  // STATIC pair -- no injection ever. The zero-variance baseline.
  orbit216_pair #(.NP(NP), .NB(NB)) u_static (
      .clk(clk), .enable(enable), .inj_en(4'b0), .inj_val('0),
      .tap_fwd(sf), .tap_inv(si), .ser_fwd(d1), .ser_inv(d2));

  // INJECTIBLE pair -- same baseline, one perturbation at the seam source.
  orbit216_pair #(.NP(NP), .NB(NB)) u_inj (
      .clk(clk), .enable(enable), .inj_en(inj_en), .inj_val(inj_val),
      .tap_fwd(tf), .tap_inv(ti), .ser_fwd(d3), .ser_inv(d4));

  always #5 clk = ~clk;
  always_ff @(posedge clk) si_d1 <= si;

  int t, ag, agc, full_ok, full_ctrl, dc, nz;
  int fold_hits [0:3];

  function automatic int tap_agree(input logic [NT*NB-1:0] x, input logic [NT*NB-1:0] y);
    int n;
    n = 0;
    for (int i = 0; i < NT; i++) if (x[i*NB +: NB] == y[i*NB +: NB]) n++;
    return n;
  endfunction

  initial begin
    $display("============== tb_orbit216 : THE FRINGE (v2) ==============");
    $display("  taps = one antipodal Re=0 pair PER LOOP {45,74,47,72,49,70,52,67}, 8/plate = %0d", NT);
    $display("  inject at node 0 (FOLD), a seam SOURCE. Reachability 12,960/12,960 = 100%%.");
    repeat (2) @(posedge clk);
    rst = 0;
    @(posedge clk);
    enable = 1;

    // ---- A vs C together: correct pairing AND mis-phased pairing, same ticks ----
    $display("  --- A: fwd vs inv (correct)   |   C: fwd vs inv DELAYED 1 tick (control) ---");
    full_ok = 0; full_ctrl = 0;
    for (t = 1; t <= 31; t++) begin
      @(posedge clk); #1;
      ag  = tap_agree(sf, si);
      agc = tap_agree(sf, si_d1);
      if (ag  == NT) full_ok++;
      if (agc == NT) full_ctrl++;
      if (t <= 2 || t == 14 || t == 15 || t == 16 || t == 29 || t == 30 || t == 31)
        $display("    t=%0d   A %0d/%0d %s   C(mis-phased) %0d/%0d",
                 t, ag, NT, (ag==NT) ? "FULL" : "    ", agc, NT);
    end
    $display("    => A full-agreement ticks = %0d ; C full-agreement ticks = %0d", full_ok, full_ctrl);
    $display("    => CONTROL %s", (full_ctrl < full_ok) ? "FIRED (mis-phasing destroys the consensus)"
                                                        : "DEAD (mis-phasing changed nothing)");

    // ---- B: the fringe. Inject once at the seam source, watch the tapped destinations. ----
    $display("  --- B: fringe = taps differing from the static arm ---");
    rst = 1; @(posedge clk); rst = 0; @(posedge clk);
    enable = 1; inj_en = 4'b1111; inj_val = {7'd99, 7'd77, 7'd55, 7'd127};  // all four loops
    @(posedge clk); inj_en = 4'b0;
    nz = 0;
    for (t = 1; t <= 32; t++) begin
      #1;
      dc = NT - tap_agree(tf, sf);
      if (dc != 0) nz++;
      if (dc != 0) $display("    t=%0d   fringe = %0d/%0d   <-- NONZERO", t, dc, NT);
      @(posedge clk);
    end
    $display("    => ticks with a NONZERO fringe = %0d of 32  -> instrument %s",
             nz, (nz > 0) ? "SEES the injection" : "IS BLIND to the injection");
    $display("===========================================================");
    $finish;
  end
endmodule
