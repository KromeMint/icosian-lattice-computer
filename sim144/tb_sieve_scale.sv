// tb_sieve_scale.sv -- the shipped wheel-30 sieve at 72-plate and 216-plate scale.
//   REGRESSION: N=8640 must reproduce what SILICON produced -- count=0x0903, chk=0x0b42
//               (silicon/rtl/sieve72_capture_silicon.csv). If it does not, nothing else counts.
//   SCALE:      N=25920 = 216 plates x 120 candidates. Oracle predicts 0x1b03 / 0x32c2.
//   CONTROL:    a deliberately corrupted seed must change the result.
`timescale 1ns/1ps
module tb_sieve_scale;
  localparam int N = `NCAND;
  logic clk=0, rst=1, go=0;
  logic [7:0] rom [0:N-1];
  logic [13:0] count; logic [15:0] chk; logic done;
  sieve72_core #(.N(N)) dut (.clk(clk), .rst(rst), .go(go), .seedrom(rom),
                             .count(count), .chk(chk), .done(done));
  always #5 clk = ~clk;
  integer cyc;
  initial begin
    $readmemh(`SEEDFILE, rom);
    @(negedge clk); rst=1; @(negedge clk); @(negedge clk); rst=0;
    @(negedge clk); go=1; @(negedge clk); go=0;
    cyc = 0;
    while (!done && cyc < 4*N + 100) begin @(negedge clk); cyc = cyc + 1; end
    $display("N=%0d  done=%0b  count=%0d (0x%04h)  chk=0x%04h  cycles=%0d", N, done, count, count, chk, cyc);
    if (N == 8640) begin
      if (count === 14'h0903 && chk === 16'h0b42)
        $display("  REGRESSION vs SILICON: PASS (count 0x0903, chk 0x0b42)");
      else
        $display("  REGRESSION vs SILICON: FAIL -- silicon said 0x0903 / 0x0b42");
    end
    if (N == 25920) begin
      if (count === 14'h1b03 && chk === 16'h32c2)
        $display("  216-PLATE SCALE vs ORACLE: PASS (count 0x1b03 = 6915, chk 0x32c2)");
      else
        $display("  216-PLATE SCALE vs ORACLE: FAIL -- oracle said 0x1b03 / 0x32c2");
    end
    $finish;
  end
endmodule
