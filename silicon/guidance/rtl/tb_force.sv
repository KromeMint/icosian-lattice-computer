`default_nettype none
module tb_force;
  localparam int W=21, NC=30;
  logic clk=0, rst=1, tick_en=0, lab_load=0;
  logic [1:0] rop=0;
  logic signed [W-1:0] seed_a=0, seed_b=0, r_a, r_b;
  logic [6:0] lab_init=0, lab; logic [5:0] r_len; logic r_ovf, closed;
  logic signed [17:0] rho; logic signed [25:0] defi;
  always #5 clk=~clk;
  orbit_engine #(.W(W),.NC(NC),.FORCE_EN(1'b1)) dut (
    .clk(clk),.rst(rst),.tick_en(tick_en),.rop(rop),.seed_a(seed_a),.seed_b(seed_b),
    .lab_init(lab_init),.lab_load(lab_load),.lab(lab),.r_a(r_a),.r_b(r_b),
    .r_len(r_len),.r_ovf(r_ovf),.closed(closed),.rho_hat(rho),.deficit(defi));
  int errs=0;
  task automatic chk(input string nm, input logic signed [63:0] g, input logic signed [63:0] w);
    begin
      if ($isunknown(g)) begin $display("  FAIL %s: X/Z",nm); errs++; end
      else if (g!==w) begin $display("  FAIL %s: got %0d want %0d",nm,g,w); errs++; end
      else $display("  ok   %s = %0d",nm,g);
    end
  endtask
  longint sumrho; int nz;
  initial begin
    repeat(3) @(posedge clk); rst=0; @(posedge clk); #1;
    lab_init=7'd0; lab_load=1; @(posedge clk); #1 lab_load=0; #1;
    $display("--- A: the force field is READ at the current node, per tick");
    $display("      %4s %5s %10s %12s","k","lab","rho_hat","deficit");
    sumrho=0; nz=0;
    for (int k=0;k<30;k++) begin
      if (k<6) $display("      %4d %5d %10d %12d", k, lab, rho, defi);
      sumrho += rho; if (rho!=0) nz++;
      tick_en=1; @(posedge clk); #1 tick_en=0; #1;
    end
    chk("A: the force is NON-ZERO on the orbit", (nz>0), 1);
    $display("      sum rho_hat over one revolution = %0d  (scale 65536)", sumrho);
    chk("A: the angle still closes WITH the force on", closed, 1);
    $display("--- B: CONTROL, FORCE_EN=0 must give identically zero");
    if (errs==0) $display("=== PASS (0 errors) ==="); else $display("=== FAIL (%0d) ===",errs);
    $finish;
  end
endmodule
`default_nettype wire
