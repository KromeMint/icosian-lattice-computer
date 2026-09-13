// Self-checking TB (verilator --binary --timing). Now runs PAST many coincidence periods -- the
// coverage gap that let the counter-wrap bug reach silicon -- so the mod-15 self-cert must stay
// clean across MANY folds. Negative control: a one-node fault in each tick-loop must fire sticky.
`timescale 1ns/1ps
module tb_interferometer;
  localparam int NB=7;
  logic clk=0, rst, load, enable;
  logic [120*NB-1:0] fwd_seed, inv_seed;
  logic ro_match, all_match, sticky_err; logic [7:0] tick_cnt;
  logic [4*NB-1:0] obs_fwd, obs_inv;
  always #5 clk=~clk;
  interferometer_unit #(.NB(NB), .FMOD(30)) dut(.clk,.rst,.load,.enable,
      .fwd_seed,.inv_seed,.ro_match,.all_match,.tick_cnt,.obs_fwd,.obs_inv,.sticky_err);

  logic [120*NB-1:0] seed;
  integer n, fails=0, folds_seen, diffs_seen;

  task automatic run_exp(input integer fault_node, input integer nticks, output logic sticky);
    begin
      inv_seed = seed; fwd_seed = seed;
      if (fault_node>=0) fwd_seed[fault_node*NB +: NB] = (seed[fault_node*NB +: NB]+1)%120;
      rst=1; load=0; enable=0; @(posedge clk); @(posedge clk);
      rst=0; load=1; @(posedge clk);
      load=0; enable=1;
      folds_seen=0; diffs_seen=0;
      repeat(nticks) begin
        @(posedge clk); #1;
        if (tick_cnt%15==0 && all_match===1'b1) folds_seen++;   // real coincidence, arms agree
        if (tick_cnt%15!=0 && all_match===1'b0) diffs_seen++;   // between folds, real fringe
      end
      sticky = sticky_err;
    end
  endtask

  logic st, s2; integer k, node;
  initial begin
    for (n=0;n<120;n=n+1) seed[n*NB +: NB]=n[NB-1:0];
    // CLEAN, 105 ticks = 7 full periods -> self-cert must stay 0 across MANY folds
    run_exp(-1, 105, st);
    $display("CLEAN 105t: sticky=%0d(want0)  folds_coincident=%0d(want>=6)  between-fold-fringe seen=%0d(want>0)",
             st, folds_seen, diffs_seen);
    if (st !==1'b0) begin $display("  FAIL: sticky fired on clean multi-period run"); fails++; end
    if (folds_seen < 6) begin $display("  FAIL: folds not coincident across periods"); fails++; end
    if (diffs_seen == 0) begin $display("  FAIL: no fringe between folds (stuck-equal)"); fails++; end

    for (k=0;k<4;k=k+1) begin
      node = (k==0)?0 : (k==1)?2 : (k==2)?4 : 18;
      run_exp(node, 60, s2);
      $display("NEG-CONTROL fault node %0d (loop %0d): sticky=%0d (want 1)", node, k, s2);
      if (s2!==1'b1) begin $display("  FAIL: sticky did NOT fire for fault at node %0d", node); fails++; end
    end

    if (fails==0) $display("\nRESULT: PASS  (clean across 7 periods; every loop's fault fires the sticky)");
    else          $display("\nRESULT: FAIL  (%0d checks failed)", fails);
    $finish;
  end
endmodule
