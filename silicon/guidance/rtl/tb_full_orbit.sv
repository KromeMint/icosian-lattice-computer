// tb_full_orbit.sv -- THE FULL ORBIT IN RTL. Angle AND radius, in hardware, together.
// ⛔⛔ THIRD INSTANCE TONIGHT OF THE SAME BUG: a strobe deasserted in the SAME TIME STEP as
//   the clock edge. The DUT can sample it either way -- here the angle saw tick_en=1 and the
//   radial lane saw rop=HOLD, so the angle advanced perfectly and the radius NEVER SEEDED
//   (len stayed 0, r=(0,0)). I hit this with wr_shift in tb_stack and again in tb_magcert.
//   ⇒ ALWAYS HOLD A STROBE PAST THE EDGE: `@(posedge clk); #1 strobe=0;`
`default_nettype none
module tb_full_orbit;
  // ⛔ W=21, NOT 20. I claimed "W=20 holds F_29, matched to NC=30" -- WRONG BY ONE BIT.
  //   The seed is 2, so the head carries 2*F_k, not F_k. MEASURED IN RTL at W=20: ovf fired
  //   at len=28 with head (242786,392836) = 2*(F_26,F_27); the next step needs 2*F_28 =
  //   635,622 > the 20-bit signed max 524,287.
  //   MEASURED matched widths: W=20 -> k<=27 · W=21 -> k<=29 (reaches NC) · W=22 -> k<=30.
  localparam int W = 21, NC = 30;
  logic clk=0, rst=1, tick_en=0, lab_load=0;
  logic [1:0] rop = 0;
  logic signed [W-1:0] seed_a=0, seed_b=0, r_a, r_b;
  logic [6:0] lab_init=0, lab;
  logic [5:0] r_len; logic r_ovf, closed;
  always #5 clk=~clk;
  localparam int HOLD=0, SEED=1, STEP=2, BACK=3;

  orbit_engine #(.W(W), .NC(NC)) dut (
    .clk(clk), .rst(rst), .tick_en(tick_en), .rop(rop),
    .seed_a(seed_a), .seed_b(seed_b), .lab_init(lab_init), .lab_load(lab_load),
    .lab(lab), .r_a(r_a), .r_b(r_b), .r_len(r_len), .r_ovf(r_ovf), .closed(closed));

  int errs=0;
  task automatic chk(input string nm, input logic signed [63:0] g, input logic signed [63:0] w);
    begin
      if ($isunknown(g)) begin $display("  FAIL %s: X/Z", nm); errs++; end
      else if (g!==w)    begin $display("  FAIL %s: got %0d want %0d", nm, g, w); errs++; end
      else               $display("  ok   %s = %0d", nm, g);
    end
  endtask

  int seen [0:119];
  int ndist, revs;
  initial begin
    repeat(3) @(posedge clk); rst=0; @(posedge clk); #1;
    lab_init=7'd0; lab_load=1; @(posedge clk); #1 lab_load=0; #1;
    seed_a=21'sd2; seed_b=21'sd0; rop=SEED; @(posedge clk); #1 rop=HOLD; #1;

    // ---- A: one full angular revolution in hardware, radius stepping with it
    $display("--- A: ONE FULL ORBIT -- tick the angle, STEP the radius, together");
    for (int i=0;i<120;i++) seen[i]=0;
    ndist=0;
    for (int k=0;k<NC;k++) begin
      if (seen[lab]==0) begin seen[lab]=1; ndist++; end
      if (k<4 || k>=NC-2)
        $display("    k=%2d  lab=%3d  r=(%0d,%0d)  len=%0d  ovf=%0b", k, lab, r_a, r_b, r_len, r_ovf);
      tick_en=1; rop=STEP; @(posedge clk); #1 tick_en=0; rop=HOLD; #1;
    end
    chk("A: 30 DISTINCT labels in one revolution", ndist, NC);
    chk("A: the ANGLE returned to its start -- closed", closed, 1);
    chk("A: label is back to 0", lab, 0);
    // at the matched width the LANE binds (len reaches NC) and ovf stays clear.
    chk("A: the radial lane reached len=NC at the matched width", r_len, NC);
    chk("A: and ovf is CLEAR -- the lane binds, not the limb", r_ovf, 0);

    // ---- B: MANY revolutions -- does the angle drift in hardware?
    $display("--- B: 200 more revolutions in hardware (6,000 ticks)");
    revs=0;
    for (int r=0;r<200;r++) begin
      for (int k=0;k<NC;k++) begin tick_en=1; @(posedge clk); #1 tick_en=0; #1; end
      if (closed && lab==0) revs++;
    end
    chk("B: ALL 200 revolutions closed exactly -- ZERO angular drift in RTL", revs, 200);
    chk("B: label still 0 after 6,000 ticks", lab, 0);

    // ---- C: the radius is REVERSIBLE in hardware alongside the angle
    $display("--- C: BACK the radius while the angle keeps ticking");
    rst=1; @(posedge clk); rst=0; @(posedge clk); #1;
    lab_init=7'd0; lab_load=1; @(posedge clk); #1 lab_load=0; #1;
    seed_a=21'sd2; seed_b=21'sd0; rop=SEED; @(posedge clk); #1 rop=HOLD; #1;
    for (int k=0;k<12;k++) begin tick_en=1; rop=STEP; @(posedge clk); #1 tick_en=0; rop=HOLD; #1; end
    for (int k=0;k<12;k++) begin tick_en=1; rop=BACK; @(posedge clk); #1 tick_en=0; rop=HOLD; #1; end
    chk("C: radius limb a returned to the seed", r_a, 21'sd2);
    chk("C: radius limb b returned to the seed", r_b, 21'sd0);
    chk("C: and the angle advanced 24 ticks meanwhile (NOT back at 0)", (lab!=0), 1);

    // ---- D: CONTROL -- no tick_en means no angular motion
    $display("--- D: CONTROL, tick_en low must freeze the angle");
    begin
      logic [6:0] l0; l0=lab;
      for (int k=0;k<20;k++) begin rop=STEP; @(posedge clk); #1 rop=HOLD; #1; end
      chk("D: angle unchanged with tick_en low", lab, l0);
    end

    if (errs==0) $display("=== PASS (0 errors) ===");
    else         $display("=== FAIL (%0d errors) ===", errs);
    $finish;
  end
endmodule
`default_nettype wire
