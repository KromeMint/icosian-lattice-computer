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
// M4 (the last ungated benchmark-#1 milestone) -- THE C^15 = -I HARDWARE SIGNING TESTBENCH, at 216 scale.
//
// SIEVE_BENCHMARK_SPEC M4: "the C^15 = -I scan-15 hardware-signing testbench (walk scan-15 vs negation)".
// TICK_NATIVE_EXPLAINER §3: the Frobenius fold IS sigma = the Galois conjugate = C^15 = -I, and primality
// reads off it. So this is not a decoration -- it signs the machine against the object primality rides on.
//
// Measured in Python first, with controls: C^15(n) == 119-n for 120/120 nodes; C^14 and C^16 both 0/120.
// rom_neg.hex is verified to BE 119-n (120/120, control 0/120), so the negation reference is the ROM the
// framework already ships.
//
// The test: walk the forward ring 15 ticks from a known seed and require every plate's state to equal the
// NEGATION of the seed, node-wise. Controls at 14 and 16 ticks must fail.
module tb_node216_sign;
  localparam int NP = 108, NB = 7, NSLOT = NP*120;

  logic clk = 0, enable = 0;
  logic [3:0] inj_en = '0;
  logic [4*NB-1:0] inj_val = '0;
  logic [NP*8*NB-1:0] tf, ti;
  logic [NSLOT*NB-1:0] stf, sti;

  node216_pair #(.NP(NP), .NB(NB)) u (
      .clk(clk), .enable(enable), .inj_en(inj_en), .inj_val(inj_val),
      .tap_fwd(tf), .tap_inv(ti), .st_fwd(stf), .st_inv(sti));

  always #5 clk = ~clk;

  logic [13:0] F15 [0:12959];
  int t, hits, miss, h14, h16, p, n;
  logic [NSLOT*NB-1:0] seedsnap;
  logic [30:0] lfsr = 31'h0BAD_F00D;

  initial begin
    $readmemh({`ICL_ROOT, "/sim144/rom_f15.hex"}, F15);
    $display("============ M4 : C^15 = -I HARDWARE SIGNING (216 scale) ============");
    $display("  reference = rom_f15.hex : F^15 = (node->NEG[node]) x (plate +0 or +3)");
    $display("  node part verified 12,960/12,960 in exact integers; controls F^14/F^16 both 0/12,960");

    @(posedge clk);
    enable = 1;
    // fill through the ports so the state is not trivially empty
    for (t = 0; t < 3240; t++) begin
      inj_en  = 4'b1111;
      inj_val = { lfsr[27:21], lfsr[20:14], lfsr[13:7], lfsr[6:0] };
      lfsr    = {lfsr[29:0], lfsr[30]^lfsr[27]};
      @(posedge clk);
    end
    inj_en = 4'b0;
    @(posedge clk); #1;
    seedsnap = stf;

    // ---- walk 14 ticks : CONTROL, must NOT be the negation ----
    for (t = 0; t < 14; t++) @(posedge clk);
    #1;
    h14 = 0;
    for (p = 0; p < NSLOT; p++)
      if (stf[F15[p]*NB +: NB] == seedsnap[p*NB +: NB]) h14++;
    $display("  CONTROL t=14 : value moved to F^15(slot) on %0d of %0d", h14, NSLOT);

    // ---- one more tick : t=15, THE FOLD. must be the negation everywhere. ----
    @(posedge clk); #1;
    hits = 0; miss = 0;
    for (p = 0; p < NSLOT; p++)
      if (stf[F15[p]*NB +: NB] == seedsnap[p*NB +: NB]) hits++; else miss++;
    $display("  t=15 FOLD    : value moved to F^15(slot) on %0d of %0d   (misses %0d)", hits, NSLOT, miss);

    // ---- t=16 : CONTROL, must NOT be the negation ----
    @(posedge clk); #1;
    h16 = 0;
    for (p = 0; p < NSLOT; p++)
      if (stf[F15[p]*NB +: NB] == seedsnap[p*NB +: NB]) h16++;
    $display("  CONTROL t=16 : value moved to F^15(slot) on %0d of %0d", h16, NSLOT);

    $display("  ---------------------------------------------------------------");
    $display("  VERDICT: %s   (controls %s)",
             (hits == NSLOT) ? "SIGNED -- C^15 = -I on every node of every plate" : "NOT SIGNED",
             (h14 < NSLOT && h16 < NSLOT) ? "FIRED" : "DEAD -- result untrustworthy");
    $display("====================================================================");
    $finish;
  end
endmodule
