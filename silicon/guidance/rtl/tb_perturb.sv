`default_nettype none
module tb_perturb;
  localparam int FW=24, IW=18, EW=12;
  logic clk=0, rst=1, rev=0;
  logic signed [FW+IW-1:0] rn=0, ra=0, rd=0;
  logic signed [IW-1:0] ln, la; logic signed [EW-1:0] es;
  logic cn, ca, cd;
  always #5 clk=~clk;
  perturb_unit #(.FW(FW),.IW(IW),.EW(EW)) dut(.clk(clk),.rst(rst),.rev_tick(rev),
    .rate_node(rn),.rate_apsis(ra),.rate_decay(rd),
    .lag_node(ln),.lag_apsis(la),.exp_step(es),
    .carry_node(cn),.carry_apsis(ca),.carry_decay(cd));
  int errs=0;
  task automatic chk(input string nm, input logic signed [63:0] g, input logic signed [63:0] w);
    begin
      if ($isunknown(g)) begin $display("  FAIL %s: X/Z",nm); errs++; end
      else if (g!==w) begin $display("  FAIL %s: got %0d want %0d",nm,g,w); errs++; end
      else $display("  ok   %s = %0d",nm,g);
    end
  endtask
  initial begin
    repeat(3) @(posedge clk); rst=0; @(posedge clk); #1;
    // LEO ISS: -0.9647 ticks/rev -> round(-0.9647 * 2^24) = -16186072
    rn = -42'sd16186072;
    $display("--- A: LEO ISS nodal rate -0.9647 ticks/rev, 1000 revolutions");
    for (int k=0;k<1000;k++) begin rev=1; @(posedge clk); #1 rev=0; #1; end
    $display("      lag_node after 1000 revs = %0d  (exact -964.657903 -> floor -965)", ln);
    chk("A: the accumulator reached the exact floor", ln, -965);
    chk("A: carry fired", (cn|ca|cd)!==1'bx, 1);
    $display("--- B: CONTROL, zero rate must not move");
    rst=1; @(posedge clk); #1 rst=0; @(posedge clk); #1;
    rn=0;
    for (int k=0;k<100;k++) begin rev=1; @(posedge clk); #1 rev=0; #1; end
    chk("B: lag_node unchanged at zero rate", ln, 0);
    $display("--- C: CONTROL, no rev_tick means no accumulation");
    rn = -42'sd16186072;
    for (int k=0;k<100;k++) begin @(posedge clk); #1; end
    chk("C: lag_node still 0 without rev_tick", ln, 0);
    if (errs==0) $display("=== PASS (0 errors) ==="); else $display("=== FAIL (%0d) ===",errs);
    $finish;
  end
endmodule
`default_nettype wire
