// tb_orbit.sv -- THE RADIAL PROPAGATION, IN RTL, ON THE REAL TWO-LIMB REPRESENTATION.
//
// ⛔ EVERY EARLIER GUIDANCE NUMBER OF MINE WAS A HOST MODEL. This drives the ACTUAL RTL:
//      rtl/fib_lane_shift.sv  -- two-limb (a,b) lanes, 30 cells, FIXED taps, NO index
//      rtl/golden_mul_cp.sv   -- CA/CB are ELABORATION CONSTANTS, so x*phi is
//                                pa = y ; pb = x + y  -> A WIRE AND ONE ADD. No multiplier.
//    STEP advances the head by *phi, BACK by *phi^-1. That IS the radial scale, already built.
//
// ⚑ MEASURED on the host first (silicon/guidance/tg_propagate2.py): the radius is a+b*phi,
//   TWO free limbs, dense in the reals; resolution is set by LIMB WIDTH, and 8-bit limbs give
//   0.2398% orbit error. ⛔ My two earlier figures (26.96%, 4.07%) both came from restricting
//   the radius to a PURE POWER -- one free integer. The ladder was my restriction.
//
// THIS TB ASKS THREE THINGS OF THE HARDWARE:
//   A. does STEP^k reproduce phi^k * seed EXACTLY, in limbs?
//   B. does BACK^k return the seed EXACTLY (reversibility)?
//   C. where does ovf fire -- i.e. what limb width does a given orbit depth cost?
`default_nettype none
module tb_orbit;
  localparam int W = 32, NL = 4, NC = 30;
  logic clk = 0, rst = 1;
  logic [1:0] op, lane;
  logic signed [W-1:0] seed_a, seed_b;
  logic signed [W-1:0] head_a0, head_b0, tail_a0, tail_b0;
  logic [5:0] len0;
  logic [3:0] ovf_lane;
  always #5 clk = ~clk;

  localparam int HOLD=0, SEED=1, STEP=2, BACK=3;

  fib_lane_shift #(.W(W), .NL(NL), .NC(NC)) dut (
    .clk(clk), .rst(rst), .op(op), .lane(lane),
    .seed_a(seed_a), .seed_b(seed_b),
    .head_a0(head_a0), .head_b0(head_b0), .tail_a0(tail_a0), .tail_b0(tail_b0),
    .len0(len0), .ovf_lane(ovf_lane));

  int errs = 0;
  task automatic chk(input string nm, input logic signed [63:0] got, input logic signed [63:0] want);
    begin
      if ($isunknown(got))   begin $display("  FAIL %s: X/Z", nm); errs++; end
      else if (got !== want) begin $display("  FAIL %s: got %0d want %0d", nm, got, want); errs++; end
      else                   $display("  ok   %s = %0d", nm, got);
    end
  endtask
  task automatic doop(input int o);
    begin op = o[1:0]; @(posedge clk); #1; end
  endtask

  // the exact host reference: phi^k * (a + b*phi) by the Fibonacci recurrence
  function automatic void ref_step(ref longint a, ref longint b);
    longint na, nb;
    begin na = b; nb = a + b; a = na; b = nb; end
  endfunction

  longint ra, rb;
  initial begin
    op = HOLD; lane = 0; seed_a = 0; seed_b = 0;
    repeat (3) @(posedge clk); rst = 0; @(posedge clk); #1;

    // ---------------- A: STEP^k == phi^k * seed, EXACTLY, in limbs
    seed_a = 32'sd2; seed_b = 32'sd0;      // r = 2 + 0*phi
    doop(SEED);
    ra = 2; rb = 0;
    $display("--- A: STEP advances the head by *phi. seed = 2 + 0*phi");
    for (int k = 1; k <= 12; k++) begin
      doop(STEP);
      ref_step(ra, rb);
      if (head_a0 !== ra[W-1:0] || head_b0 !== rb[W-1:0]) begin
        $display("  FAIL A: k=%0d rtl=(%0d,%0d) ref=(%0d,%0d)", k, head_a0, head_b0, ra, rb);
        errs++;
      end else if (k <= 6 || k == 12)
        $display("    k=%2d  head = (%0d, %0d)   ref = (%0d, %0d)   ok", k, head_a0, head_b0, ra, rb);
    end
    chk("A: 12 STEPs all exact (limb-for-limb vs the Fibonacci recurrence)", errs, 0);
    chk("A: no overflow at 12 steps on 32-bit limbs", ovf_lane[0], 0);

    // ---------------- B: BACK^k returns the seed EXACTLY -- reversibility
    $display("--- B: BACK must undo STEP exactly (the down arm, in the radial axis)");
    for (int k = 0; k < 12; k++) doop(BACK);
    #1;
    chk("B: head_a back to the seed", head_a0, 32'sd2);
    chk("B: head_b back to the seed", head_b0, 32'sd0);

    // ---------------- C: THE BINDING CONSTRAINT IS THE LANE, NOT THE LIMB
    // ⛔⛔ MY FIRST VERSION OF THIS TEST DROVE STEP UNTIL ovf FIRED AND FAILED, because ovf
    //   NEVER FIRES. MEASURED: the head FREEZES at len0 == NC. Step 29 is the last one that
    //   moves; (635622, 1028458) then holds from k=29 to k=50 and the seed (2,0) appears at
    //   the TAIL. The module says so in its OWN header -- "len saturates at NC, so nothing
    //   wraps 29->0" -- and I tested for overflow anyway.
    //   ⇒ THE RADIAL BUDGET IS CELL COUNT: NC=30 gives dynamic range phi^29 = 1,149,851x.
    //   ⇒ AND THE LIMBS ARE OVER-PROVISIONED: 32-bit holds F_46, so k=46 of range, while only
    //     k=29 is reachable. W=20 holds F_29 EXACTLY -- matched to NC=30. 12 bits per limb are
    //     paying for range the lane cannot deliver.
    $display("--- C: the head FREEZES at len0 == NC. The lane is the budget, not the limb.");
    rst = 1; @(posedge clk); rst = 0; @(posedge clk); #1;
    seed_a = 32'sd2; seed_b = 32'sd0; doop(SEED);
    begin
      logic signed [W-1:0] froze_a, froze_b;
      int kfreeze = -1;
      froze_a = 'x; froze_b = 'x;
      for (int k = 1; k <= 45; k++) begin
        logic signed [W-1:0] pa, pb;
        pa = head_a0; pb = head_b0;
        doop(STEP);
        if (kfreeze < 0 && head_a0 === pa && head_b0 === pb) begin
          kfreeze = k; froze_a = head_a0; froze_b = head_b0;
        end
      end
      $display("    head stopped advancing at STEP k = %0d, holding (%0d, %0d); len0 = %0d",
               kfreeze, froze_a, froze_b, len0);
      chk("C: the head FREEZES (the lane saturates) rather than overflowing", (kfreeze > 0), 1);
      chk("C: it freezes at NC, i.e. k = NC", kfreeze, NC);
      chk("C: len0 is pinned at NC", len0, NC);
      chk("C: ⛔ ovf NEVER fires -- 32-bit limbs are never stressed", ovf_lane[0], 0);
      chk("C: the seed has reached the TAIL (the lane is full, not wrapped)", tail_a0, 32'sd2);
    end

    // ---------------- D: CONTROL -- a HOLD must not move the head
    $display("--- D: CONTROL, HOLD must be inert");
    rst = 1; @(posedge clk); rst = 0; @(posedge clk); #1;
    seed_a = 32'sd3; seed_b = 32'sd1; doop(SEED);
    begin
      logic signed [W-1:0] h0a, h0b;
      h0a = head_a0; h0b = head_b0;
      repeat (5) doop(HOLD);
      chk("D: HOLD left head_a unchanged", head_a0, h0a);
      chk("D: HOLD left head_b unchanged", head_b0, h0b);
    end

    if (errs == 0) $display("=== PASS (0 errors) ===");
    else           $display("=== FAIL (%0d errors) ===", errs);
    $finish;
  end
endmodule
`default_nettype wire
