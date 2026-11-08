// perturb_unit.sv -- SECULAR PERTURBATIONS AS FRACTIONAL CARRY ACCUMULATORS.
//
// ⚑ THE MECHANISM WAS ALREADY IN THE MACHINE: "1080 = 180 x 3 x 2 BY CARRY". A secular rate
//   times a tick is an INCREMENT, and an increment that crosses a tick CARRIES. So a
//   perturbation is ONE ADD per revolution -- no integrator, no per-step force evaluation.
//
// MEASURED (silicon/guidance, this watch):
//   * rounding the J2 nodal regression to a whole lag tick FAILS: the per-revolution
//     regression is 0.013-0.322 deg and one tick is 1/3 deg, so EVERY orbit class is
//     SUB-TICK. Rounding gives 3.7%-100% error.
//   * ACCUMULATING instead, with a 24-bit fraction, tracks the secular rate to ~1e-5 TICKS
//     over 1,000 revolutions (~3e-6 deg) for LEO/SSO/MEO/GEO/Molniya.
//   * the secular rates are CONSTANTS PER ORBIT -- they do not depend on where the body is.
//     That is why this is cheap.
//
// ⛔ WHAT THIS DOES *NOT* COVER, and I am not claiming it: short-period (non-secular) terms,
//    drag varying with density along the orbit, third-body with a moving perturber, SRP with
//    eclipse. Those are state-dependent and DO need per-step evaluation.
`default_nettype none

module perturb_unit #(
    parameter int FW   = 24,   // fraction bits of a tick
    parameter int IW   = 18,   // integer tick count (signed)
    parameter int EW   = 12    // radial exponent, signed
) (
    input  var logic clk, rst,
    input  var logic rev_tick,                      // one pulse per revolution
    // per-orbit CONSTANT rates, loaded once. Signed, in units of 2^-FW ticks per revolution.
    input  var logic signed [FW+IW-1:0] rate_node,  // J2 nodal regression
    input  var logic signed [FW+IW-1:0] rate_apsis, // apsidal rotation
    input  var logic signed [FW+IW-1:0] rate_decay, // radial decay (drag/SRP along-track)
    // outputs: whole-tick lag offsets and the radial exponent step, after carry
    output var logic signed [IW-1:0] lag_node,
    output var logic signed [IW-1:0] lag_apsis,
    output var logic signed [EW-1:0] exp_step,
    output var logic carry_node, carry_apsis, carry_decay
);
  // ⚑ ONE ADD AND A CARRY PER CHANNEL. The accumulator holds the FRACTION; the integer part
  //   is the lag the scheduler already consumes. No multiplier anywhere.
  logic signed [FW+IW-1:0] acc_n, acc_a, acc_d;
  logic signed [IW-1:0]    whole_n, whole_a;
  logic signed [EW-1:0]    whole_d;

  always_ff @(posedge clk) begin
    if (rst) begin
      acc_n <= '0; acc_a <= '0; acc_d <= '0;
      whole_n <= '0; whole_a <= '0; whole_d <= '0;
      carry_node <= 1'b0; carry_apsis <= 1'b0; carry_decay <= 1'b0;
    end else if (rev_tick) begin
      // the add
      acc_n <= acc_n + rate_node;
      acc_a <= acc_a + rate_apsis;
      acc_d <= acc_d + rate_decay;
      // the carry: the integer part advances when the fraction crosses a whole tick.
      // ⚑ this is a SHIFT and a COMPARE -- the >>> FW is free (a wire slice).
      carry_node  <= ((acc_n + rate_node) >>> FW) != (acc_n >>> FW);
      carry_apsis <= ((acc_a + rate_apsis) >>> FW) != (acc_a >>> FW);
      carry_decay <= ((acc_d + rate_decay) >>> FW) != (acc_d >>> FW);
      whole_n <= IW'((acc_n + rate_node)  >>> FW);
      whole_a <= IW'((acc_a + rate_apsis) >>> FW);
      whole_d <= EW'((acc_d + rate_decay) >>> FW);
    end
  end
  assign lag_node  = whole_n;
  assign lag_apsis = whole_a;
  assign exp_step  = whole_d;

endmodule

`default_nettype wire
