// tb_zclock.sv -- GENERATED, so the reference cannot drift from the DUT (M83).
// THE CLOCK, FORWARD, NO SOLVE. Oracle = native_clock_ref.ref_series, the SAME function the
// generator used, so there is ONE source of truth.
// ⛔ PLANTED FAULT: zclock_bad's C literal is off by 2^20 LSB.
`default_nettype none
module tb_zclock;
  `include "zclock_vectors.vh"
  localparam int WY = 24, WA = 48;
  logic clk = 0, rst = 1, en = 0;
  always #5 clk = ~clk;
  logic signed [WY-1:0] Y [0:1];
  logic signed [WA-1:0] t [0:1], tb_ [0:1];
  logic ov, ovb;
  zclock     #(.WY(WY), .WT(WTV), .WA(WA)) dut (.clk(clk),.rst(rst),.en(en),.Y(Y),.t(t),.t_ovf(ov));
  zclock_bad #(.WY(WY), .WT(WTV), .WA(WA)) bad (.clk(clk),.rst(rst),.en(en),.Y(Y),.t(tb_),.t_ovf(ovb));
  int nchk = 0, nbad = 0, nbadf = 0;
  initial begin
    repeat (2) @(posedge clk);
    rst = 0; en = 1;
    for (int k = 0; k < 30; k++) begin
      Y[0] = WY'(CK_Y0[k]); Y[1] = WY'(CK_Y1[k]);
      #1;
      nchk += 2;
      if (t[0] !== WA'(CK_T0[k])) begin nbad++; if (nbad<4) $display("  MISMATCH t0 k=%0d got %0d want %0d", k, t[0], CK_T0[k]); end
      if (t[1] !== WA'(CK_T1[k])) begin nbad++; if (nbad<4) $display("  MISMATCH t1 k=%0d got %0d want %0d", k, t[1], CK_T1[k]); end
      if (tb_[0] !== WA'(CK_T0[k])) nbadf++;
      if (tb_[1] !== WA'(CK_T1[k])) nbadf++;
      if (k < 29) @(posedge clk);
    end
    $display("");
    $display("  comparisons      : %0d", nchk);
    $display("  clock mismatches : %0d", nbad);
    $display("  PLANTED FAULT    : %0d  (must be > 0)", nbadf);
    $display("  t_ovf            : %0b", ov);
    if (nbad == 0 && nbadf > 0 && ov === 1'b0)
      $display("=== PASS  30 ticks, the clock runs forward with NO SOLVE");
    else
      $display("=== FAIL  nbad=%0d nbadf=%0d ov=%0b", nbad, nbadf, ov);
    $finish;
  end
endmodule
`default_nettype wire
