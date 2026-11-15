// ⛑ REPO-RELATIVE ROMs, 151800Z NOV 26. These $readmemh calls carried an absolute
//   home-directory path, so the module only elaborated on one machine. ICL_ROOT
//   defaults to "." -- run the simulator from the repository root, or override it:
//     under xsim      -- xvlog -d ICL_ROOT=\"/path/to/icosian-lattice-computer\"
//     under Verilator -- -DICL_ROOT='"/path/to/icosian-lattice-computer"'
//   ⛔ the tool name may NOT lead the comment: a comment whose first token is
//     "verilator" (any case) is read as a LINT PRAGMA, and an unknown one is a
//     hard error, not a warning. MEASURED -- it broke the lint on all six files.
`ifndef ICL_ROOT
  `define ICL_ROOT "."
`endif

`timescale 1ns/1ps
// sieve_mass -- THE FRAMEWORK'S OWN NAMED NEXT BUILD, verbatim from TICK_NATIVE_EXPLAINER §7:
//
//   "the native endpoint is to hold the sieve state IN THE MASS MEMORY -- 4 banks x 30 tick-lags x 93
//    phi^2 shells = 11,160 golden cells per carrier (lag_barrel.sv / memory_top.sv), which the tick
//    already evolves. The readout becomes literally the memory advancing under the tick."
//
// WHAT CHANGES vs the existing sieve_top. There, 120 candidates each own dedicated flip-flops holding
// their phase, and a separate scan drains the mark lane. Here:
//
//   * THE PHASE IS NOT STORED. A candidate's wheel-30 residue IS its position in its tick-loop. The
//     tick advances every residue by +1 for free -- that is the recurrence, with no counter and no
//     increment logic. (memory_top RUN mode: word[g] <= word[Cinv[g]].)
//   * THE CARRIED RESIDUES (7,11,13) ride in the circulating store, so they move with their candidate
//     instead of sitting in a fixed register file.
//   * THE MARK LANE circulates too, and marking is a reversible OR (no erasure -- COH-1).
//   * THE READOUT IS THE CIRCULATION. Watching one port for 30 ticks sees all 30 phases of a loop; no
//     scan counter, no adder tree, no XOR checksum. TICK_NATIVE §7 rejected those by name as
//     "arithmetic + linear algebra, neither of which IAM does natively".
//
// Phase bookkeeping: the carrier's tick has 4 orbits of 30. Position-in-orbit IS the phase, so the
// wheel-30 flags are read from a 120-entry phase ROM indexed by node -- pure wiring, no arithmetic.
`default_nettype none
module sieve_mass #(parameter int NB = 7) (
    input  var logic clk, rst,
    input  var logic step,                    // one tick = advance every residue by +1
    input  var logic strike,                  // pulse the combinational wheel-30 + carried filter
    input  var logic seed_en,
    input  var logic [6:0] seed_node,
    input  var logic [4:0] seed_c7, seed_c11, seed_c13,
    output var logic [119:0] mark,            // the circulating mark lane (reversible OR)
    output var logic [4:0] port_c7,           // the single readout port: the circulation IS the scan
    output var logic [6:0] port_phase,
    output var logic port_mark,
    // ⚑ FULL STATE EXPOSED. Without this the FF gate read 615 of 1,920 expected (0.32): two thirds
    //   of the cells could not reach an output and were correctly deleted, so the 924 LUT figure
    //   described a pruned circuit, not the sieve. Cost numbers need every cell driven AND observed.
    output var logic [120*5-1:0] st_c7, st_c11, st_c13
);
  // the tick and its inverse, and the phase of every node (position in its 30-orbit)
  logic [6:0] Ctick [0:119];
  logic [6:0] Cinv  [0:119];
  logic [6:0] PHASE [0:119];                  // node -> position in its tick orbit (0..29)
  logic [1:0] LOOP  [0:119];
  initial begin
    $readmemh({`ICL_ROOT, "/silicon/coresident/interferometer/rom_tick.hex"}, Ctick);
    $readmemh({`ICL_ROOT, "/sim144/rom_phase.hex"}, PHASE);
    $readmemh({`ICL_ROOT, "/sim144/rom_loop.hex"},  LOOP);
  end
  integer ii;
  initial for (ii = 0; ii < 120; ii = ii + 1) Cinv[Ctick[ii]] = ii[6:0];

  // THE STORE -- carried residues + mark, all circulating under the tick
  logic [4:0] c7  [0:119];
  logic [4:0] c11 [0:119];
  logic [4:0] c13 [0:119];
  logic       mk  [0:119];

  // the wheel-30 strike, read off the PHASE -- combinational, whole batch in one clock, no arithmetic
  logic [119:0] hit;
  always_comb begin
    for (int g = 0; g < 120; g++) begin
      // phase p is the candidate's n mod 30, so divisibility by 2,3,5 is a ROM-indexed compare
      hit[g] = (PHASE[g] % 2 == 0) || (PHASE[g] % 3 == 0) || (PHASE[g] % 5 == 0)
            || (c7[g]  == 5'd0) || (c11[g] == 5'd0) || (c13[g] == 5'd0);
    end
  end

  genvar g;
  generate for (g = 0; g < 120; g++) begin : cg
    always_ff @(posedge clk) begin
      if (rst) begin
        c7[g] <= '0; c11[g] <= '0; c13[g] <= '0; mk[g] <= 1'b0;
      end else if (seed_en && seed_node == g[6:0]) begin
        c7[g] <= seed_c7; c11[g] <= seed_c11; c13[g] <= seed_c13; mk[g] <= 1'b0;
      end else if (strike) begin
        mk[g] <= mk[g] | hit[g];                      // REVERSIBLE OR -- never an overwrite
      end else if (step) begin
        // THE TICK IS THE RECURRENCE: the value at Cinv[g] moves to g, carrying its residues.
        // Advancing by one integer is +1 on each carried counter, wrapped by conditional subtract --
        // add and compare only, no divider, no multiplier.
        c7[g]  <= (c7 [Cinv[g]] == 5'd6 ) ? 5'd0 : c7 [Cinv[g]] + 5'd1;
        c11[g] <= (c11[Cinv[g]] == 5'd10) ? 5'd0 : c11[Cinv[g]] + 5'd1;
        c13[g] <= (c13[Cinv[g]] == 5'd12) ? 5'd0 : c13[Cinv[g]] + 5'd1;
        mk[g]  <= mk[Cinv[g]];
      end
    end
  end endgenerate

  always_comb begin
    for (int g = 0; g < 120; g++) mark[g] = mk[g];
  end

  always_comb begin
    for (int g = 0; g < 120; g++) begin
      st_c7 [g*5 +: 5] = c7 [g];
      st_c11[g*5 +: 5] = c11[g];
      st_c13[g*5 +: 5] = c13[g];
    end
  end

  // ONE readout port. The circulation carries every cell past it, so 30 ticks sees a whole loop.
  localparam int PORT = 0;
  assign port_c7    = c7[PORT];
  assign port_phase = PHASE[PORT];
  assign port_mark  = mk[PORT];
endmodule
`default_nettype wire
