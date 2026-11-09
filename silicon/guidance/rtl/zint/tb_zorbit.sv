// tb_zorbit.sv -- THE LEGIT RUN. The RTL emits the orbit; plate1's own qmul is the oracle.
// ⛔ A PLANTED FAULT RUNS FIRST: zorbit_bad has ONE projection literal bumped by 1 LSB.
//    If the checker does not fail on it, the checker is not a checker (M51's rule).
// ⛔ The verdict line must not contain the failure token on the success path.
`default_nettype none
module tb_zorbit;
  `include "zorbit_vectors.vh"
  logic clk = 0, rst = 1, en = 0;
  always #5 clk = ~clk;

  logic signed [2:0] seed [0:7];
  initial for (int i = 0; i < 8; i++) seed[i] = 3'(SEED_LIMB[i]);

  localparam int WW = 24;
  logic signed [WW-1:0] X [0:1], Y [0:1], Xb [0:1], Yb [0:1];
  logic ef, ov, efb, ovb;
  zorbit     #(.LW(3), .WN(24), .W(WW)) dut  (.clk(clk), .rst(rst), .en(en), .seed(seed),
                                              .X(X),  .Y(Y),  .exact_fail(ef),  .ovf_any(ov));
  zorbit_bad #(.LW(3), .WN(24), .W(WW)) duth (.clk(clk), .rst(rst), .en(en), .seed(seed),
                                              .X(Xb), .Y(Yb), .exact_fail(efb), .ovf_any(ovb));

  int nchk = 0, nbad = 0, nbadf = 0;
  task automatic cmp(int k);
    nchk += 4;
    if (X[0] !== WW'(EXP_X0[k])) begin
      nbad++; $display("  MISMATCH k=%0d X0 got %0d want %0d", k, X[0], EXP_X0[k]); end
    if (X[1] !== WW'(EXP_X1[k])) begin
      nbad++; $display("  MISMATCH k=%0d X1 got %0d want %0d", k, X[1], EXP_X1[k]); end
    if (Y[0] !== WW'(EXP_Y0[k])) begin
      nbad++; $display("  MISMATCH k=%0d Y0 got %0d want %0d", k, Y[0], EXP_Y0[k]); end
    if (Y[1] !== WW'(EXP_Y1[k])) begin
      nbad++; $display("  MISMATCH k=%0d Y1 got %0d want %0d", k, Y[1], EXP_Y1[k]); end
    // the planted-fault DUT, same oracle
    if (Xb[0] !== WW'(EXP_X0[k])) nbadf++;
    if (Xb[1] !== WW'(EXP_X1[k])) nbadf++;
    if (Yb[0] !== WW'(EXP_Y0[k])) nbadf++;
    if (Yb[1] !== WW'(EXP_Y1[k])) nbadf++;
  endtask

  initial begin
    repeat (2) @(posedge clk);
    rst = 0; en = 1;
    #1;
    cmp(0);                          // k=0: the registers hold the seed
    for (int k = 1; k < 30; k++) begin
      @(posedge clk); #1;
      cmp(k);
    end
    $display("");
    $display("  checks run                 : %0d", nchk);
    $display("  clean DUT mismatches       : %0d", nbad);
    $display("  PLANTED-FAULT mismatches   : %0d   (must be > 0 or the checker is blind)", nbadf);
    $display("  clean exact_fail / ovf_any : %0b / %0b", ef, ov);
    if (nbad == 0 && nbadf > 0 && ef === 1'b0 && ov === 1'b0)
      $display("=== PASS  30 phases, 120 integer comparisons, oracle = plate1 qmul");
    else
      $display("=== FAIL  nbad=%0d nbadf=%0d ef=%0b ov=%0b", nbad, nbadf, ef, ov);
    $finish;
  end
endmodule
`default_nettype wire
