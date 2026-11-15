// tb_sieve_perm.sv -- MEASURE the parallel permutation drain at 216 plates.
// The machine emits NP survivor bits per cycle; the COUNT is done here, consumer-side,
// exactly as the core's header insists. Oracle: 6,915 survivors at N=25,920.
`timescale 1ns/1ps
module tb_sieve_perm;
  localparam int N = `NCAND, PLATE = 120, NP = N/PLATE;
  logic clk=0, rst=1, go=0;
  logic [7:0] rom [0:N-1];
  logic [NP-1:0] surv; logic valid, done;
  sieve72_perm_core #(.N(N), .PLATE(PLATE)) dut (
      .clk(clk), .rst(rst), .go(go), .seedrom(rom),
      .surv(surv), .valid(valid), .done(done));
  always #5 clk = ~clk;
  integer cyc, drain, total, k;
  initial begin
    $readmemh(`SEEDFILE, rom);
    total = 0; drain = 0;
    @(negedge clk); rst=1; @(negedge clk); @(negedge clk); rst=0;
    @(negedge clk); go=1; @(negedge clk); go=0;
    cyc = 0;
    while (!done && cyc < 8*PLATE + 200) begin
      @(negedge clk);
      cyc = cyc + 1;
      if (valid) begin
        drain = drain + 1;
        for (k = 0; k < NP; k = k + 1) if (surv[k]) total = total + 1;
      end
    end
    $display("N=%0d  NP=%0d plates  PLATE=%0d", N, NP, PLATE);
    $display("  drain cycles with valid=1 : %0d   (one per plate position)", drain);
    $display("  total cycles to done      : %0d", cyc);
    $display("  survivors counted off the stream: %0d", total);
    if (N == 25920)
      $display("  vs ORACLE 6915: %s", (total == 6915) ? "PASS" : "FAIL");
    if (N == 8640)
      $display("  vs SILICON-verified 2307: %s", (total == 2307) ? "PASS" : "FAIL");
    $display("  survivor bits per cycle   : %0d", NP);
    $finish;
  end
endmodule
