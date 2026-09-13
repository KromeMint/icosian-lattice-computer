// Self-checking TB for one interferometer unit (verilator --binary --timing). Verifies:
//   - clean: arms COINCIDE at the fold (tick 15) and return (tick 30); DIFFER between (tick 5)
//     = a real fringe; Q8-seam fringe (ro_match) constructive at the fold; self-cert sticky STAYS 0.
//   - NEGATIVE CONTROLS (must fire): one-node seed fault in each tick-loop {0,1,2,3} -> sticky=1.
// Self-cert is self-timed inside the unit (strobes at tick 15/30); the TB just runs enable.
`timescale 1ns/1ps
module tb_interferometer;
  localparam int NB=7;
  logic clk=0, rst, load, enable;
  logic [120*NB-1:0] fwd_seed, inv_seed;
  logic ro_match, all_match, sticky_err; logic [7:0] tick_cnt;
  always #5 clk=~clk;
  interferometer_unit #(.NB(NB)) dut(.clk,.rst,.load,.enable,
      .fwd_seed,.inv_seed,.ro_match,.all_match,.tick_cnt,.sticky_err);

  logic [120*NB-1:0] seed;
  integer n, fails=0;
  logic am5, am15, rm15, am30;

  task automatic run_exp(input integer fault_node, output logic sticky);
    begin
      inv_seed = seed; fwd_seed = seed;
      if (fault_node>=0) fwd_seed[fault_node*NB +: NB] = (seed[fault_node*NB +: NB]+1)%120;
      rst=1; load=0; enable=0; @(posedge clk); @(posedge clk);
      rst=0; load=1; @(posedge clk);
      load=0; enable=1;
      am5='x; am15='x; rm15='x; am30='x;
      repeat(34) begin
        @(posedge clk); #1;
        if (tick_cnt==8'd5)  begin am5=all_match; end
        if (tick_cnt==8'd15) begin am15=all_match; rm15=ro_match; end
        if (tick_cnt==8'd30) begin am30=all_match; end
      end
      sticky = sticky_err;
    end
  endtask

  logic st, s2; integer k, node;
  initial begin
    for (n=0;n<120;n=n+1) seed[n*NB +: NB]=n[NB-1:0];
    run_exp(-1, st);
    $display("CLEAN: fold(t15) all_match=%0d(want1) ro_match=%0d(want1) | mid(t5) all_match=%0d(want0) | return(t30) all_match=%0d(want1) | sticky=%0d(want0)",
             am15, rm15, am5, am30, st);
    if (am15!==1'b1) begin $display("  FAIL: no fold coincidence"); fails++; end
    if (rm15!==1'b1) begin $display("  FAIL: Q8 fringe not constructive at fold"); fails++; end
    if (am5 !==1'b0) begin $display("  FAIL: arms coincide mid-run (no fringe / stuck-equal)"); fails++; end
    if (am30!==1'b1) begin $display("  FAIL: no return at t=30"); fails++; end
    if (st  !==1'b0) begin $display("  FAIL: sticky fired on a clean run"); fails++; end

    for (k=0;k<4;k=k+1) begin
      node = (k==0)?0 : (k==1)?2 : (k==2)?4 : 18;   // reps of loops 0,1,2,3 (0,18 in Q8-loops; 2,4 private)
      run_exp(node, s2);
      $display("NEG-CONTROL fault node %0d (loop %0d): sticky=%0d (want 1)", node, k, s2);
      if (s2!==1'b1) begin $display("  FAIL: sticky did NOT fire for fault at node %0d", node); fails++; end
    end

    if (fails==0) $display("\nRESULT: PASS  (clean self-certs; every loop's fault fires the sticky)");
    else          $display("\nRESULT: FAIL  (%0d checks failed)", fails);
    $finish;
  end
endmodule
