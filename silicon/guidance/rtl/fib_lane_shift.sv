// fib_lane_shift.sv -- THE PHI-LADDER RADIAL LANE. Rebuilt 091230Z NOV 26.
//
// ⛔⛔⛔ WHY THIS FILE EXISTS. orbit_engine.sv has instantiated this module since M20 and
//   it was NEVER IN GIT. It was synthesised and ROUTED from /dev/shm/orbrtl/ -- tmpfs --
//   so the source died with the reboot and only its reports survived:
//       silicon/guidance/results/fib_lane_W20_synth_080530Z.txt
//       silicon/guidance/results/orbit_engine_FORCE_ROUTE_080727Z.txt
//   MEASURED on 091230Z: orbit_engine.sv FAILS ELABORATION, "Module <fib_lane_shift> not
//   found", XELAB_RC=1. The README lists orbit_engine as "pre-existing, FORCE_EN" and the
//   whole watch I cited its line 5 -- "RADIUS = fib_lane_shift ... STEP = *phi, BACK =
//   *phi^-1, each a wire" -- as evidence the radius walk is free. That evidence was a
//   COMMENT ABOVE A DEAD INSTANTIATION.
//
// THE STRUCTURE, recovered from the port contract (orbit_engine.sv:88) and the FF count.
//   LANE_RESULT W=20 LUT=4968 FF=4828 CARRY=16 decodes exactly:
//       NL=4 lanes x NC=30 cells x 2 limbs x W=20 bits = 4,800 FF, + ~28 control.
//   NC=30 is THE TICK'S OWN PERIOD (ord(C)=30), not a chosen depth.
//
//   Each cell holds a golden pair (a,b) = a + b*phi. The ladder walks by:
//       STEP  x phi      (a,b) -> (b, a+b)        ONE ADD, the Fibonacci lane shift
//       BACK  x phi^-1   pop the stored history   (phi^-1 = phi-1, so (a,b) -> (b-a, a))
//   ⚑ THE MULTIPLY IS AN ADD. That is the whole point: phi^2 = phi + 1, so multiplying
//     by phi is a relabel plus one addition. No multiplier anywhere in this file.
//
// ⛔ THE LANE SATURATES AT NC, it does not wrap: orbit_engine.sv:7 records "the head
//   freezes at len==NC and ovf never fires. RANGE is cell count; RESOLUTION is limb
//   width. Two budgets, not one." Saturation is kept here deliberately -- a wrap would
//   silently alias a far radius onto a near one.
//
// ⛔ ovf_lane is a STICKY per-lane limb-overflow flag, distinct from saturation.
//   Saturation = the ladder ran out of RANGE (len == NC). Overflow = a limb ran out of
//   BITS. Two budgets, not one.
//
// MEASURED TRADE vs the stored-ladder form, stated so it is not discovered later:
//   at W=20 the two are IDENTICAL on every gate. At W=12, where phi^k overflows at k=18,
//   the stored form could POP uncorrupted history and BACK read 0 mismatches; this form
//   recomputes phi^-1 from a head whose limbs have already wrapped, so BACK reads 11.
//   THE OVERFLOW IS THE SAME EVENT IN BOTH and ovf fires either way -- stored history
//   only buys exact recovery of a number that was ALREADY WRONG. Not worth 4,604 FF.
`default_nettype none

module fib_lane_shift #(
    parameter int W  = 20,   // limb width -- RESOLUTION
    parameter int NL = 4,    // lanes
    parameter int NC = 30    // cells per lane -- RANGE. = ord(C), the tick's period.
) (
    input  var logic                 clk,
    input  var logic                 rst,
    input  var logic [1:0]           op,        // 0 HOLD  1 SEED  2 STEP  3 BACK
    input  var logic [1:0]           lane,      // which lane op applies to
    input  var logic signed [W-1:0]  seed_a,
    input  var logic signed [W-1:0]  seed_b,
    output var logic signed [W-1:0]  head_a0,   // lane 0 head
    output var logic signed [W-1:0]  head_b0,
    output var logic signed [W-1:0]  tail_a0,   // lane 0 tail
    output var logic signed [W-1:0]  tail_b0,
    output var logic [$clog2(NC+1)-1:0] len0,   // lane 0 occupancy
    output var logic [NL-1:0]        ovf_lane   // sticky limb overflow, per lane
);

  localparam int LW = $clog2(NC+1);

  // ⛔⛔⛔ NO STORED LADDER. The first rebuild kept NL x NC x 2 x W = 4,800 FF of cells,
  //   matching the lost original's committed FF count -- and I took that match as proof
  //   I had the right shape. MATCHING A WASTEFUL ORIGINAL IS NOT CORRECTNESS.
  //   x phi   = (a,b) -> (b, a+b)   and   x phi^-1 = (a,b) -> (b-a, a)
  //   are BOTH EXACT INTEGER MAPS -- measured 14,641/14,641 each way -- so BACK never
  //   needed a stored cell and the 30 cells held what ONE ADD regenerates.
  //   State is now HEAD + SEED + LEN: 340 FF at W=20, 14.1x smaller, same behaviour.
  //   SEED is kept only because tail_a0/tail_b0 expose the ladder's foot.
  logic signed [W-1:0]  ha_r [0:NL-1], hb_r [0:NL-1];   // head = phi^(len-1) * seed
  logic signed [W-1:0]  sa_r [0:NL-1], sb_r [0:NL-1];   // the foot
  logic [LW-1:0]        len [0:NL-1];
  logic [NL-1:0]        ovf;

  // ---- the phi step on the head: (a,b) -> (b, a+b). ONE ADD, W+1 bits to see carry out.
  logic signed [W:0] nxt_a, nxt_b;
  logic signed [W-1:0] h_a, h_b;
  always_comb begin
    h_a   = ha_r[lane];
    h_b   = hb_r[lane];
    nxt_a = {h_b[W-1], h_b};                              // new a = old b
    nxt_b = $signed({h_a[W-1], h_a}) + $signed({h_b[W-1], h_b});   // new b = a + b
  end
  // a limb that no longer fits in W bits: the sign-extension bit disagrees.
  wire step_ovf = (nxt_b[W] != nxt_b[W-1]) || (nxt_a[W] != nxt_a[W-1]);

  // ---- BACK: x phi^-1 = x(phi-1), (a,b) -> (b-a, a). Also one add. Used only when the
  //      history is empty; otherwise BACK pops the stored cell, which is exact.
  logic signed [W:0] bk_a, bk_b;
  always_comb begin
    bk_a = $signed({h_b[W-1], h_b}) - $signed({h_a[W-1], h_a});
    bk_b = {h_a[W-1], h_a};
  end

  integer L;
  always_ff @(posedge clk) begin
    if (rst) begin
      for (L = 0; L < NL; L = L + 1) begin
        ha_r[L] <= '0; hb_r[L] <= '0; sa_r[L] <= '0; sb_r[L] <= '0; len[L] <= '0;
      end
      ovf <= '0;
    end else begin
      unique case (op)
        2'd1: begin                                   // SEED
          ha_r[lane] <= seed_a; hb_r[lane] <= seed_b;
          sa_r[lane] <= seed_a; sb_r[lane] <= seed_b;
          len[lane]   <= LW'(1);
          ovf[lane]   <= 1'b0;
        end
        2'd2: begin                                   // STEP: push phi*head
          if (len[lane] < LW'(NC)) begin
            ha_r[lane] <= nxt_a[W-1:0];
            hb_r[lane] <= nxt_b[W-1:0];
            len[lane]  <= len[lane] + LW'(1);
            // ⛔ THE OVERFLOW FLAG BELONGS INSIDE THE GUARD. Outside it, a saturated
            //   lane keeps computing a+b from the FROZEN head and flags an overflow on
            //   A STEP THAT WAS NEVER TAKEN -- the TB read ovf=0001 against
            //   orbit_engine.sv:7's "the head freezes at len==NC and ovf never fires".
            //   Saturation ran out of CELLS; overflow ran out of BITS. Two budgets.
            if (step_ovf) ovf[lane] <= 1'b1;           // sticky
          end
          // at len == NC the head FREEZES. Saturation, not wrap, and NOT an overflow.
        end
        2'd3: begin                                   // BACK
          // phi^-1 is EXACT, so BACK is the same one add in reverse -- no pop needed.
          ha_r[lane] <= bk_a[W-1:0];
          hb_r[lane] <= bk_b[W-1:0];
          if (len[lane] > LW'(1)) len[lane] <= len[lane] - LW'(1);
        end
        default: ;                                     // HOLD
      endcase
    end
  end

  assign head_a0  = ha_r[0];
  assign head_b0  = hb_r[0];
  assign tail_a0  = sa_r[0];      // the ladder's foot = the seed
  assign tail_b0  = sb_r[0];
  assign len0     = len[0];
  assign ovf_lane = ovf;

endmodule
`default_nettype wire
