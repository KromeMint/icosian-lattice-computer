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
// Does the MASS-MEMORY sieve agree with an INDEPENDENT integer oracle?
//
// ⛔ MY FIRST VERSION OF THIS TEST WAS CIRCULAR. It computed the {2,3,5} flags from PHASE[g] -- the same
//    ROM the DUT reads -- so it could only prove the DUT matched my own assumption. And the assumption
//    was wrong: I seeded candidate n=2+g at node g, which satisfies PHASE[g]==n mod 30 on only 6 of 120
//    nodes. It passed with 0 mismatches regardless.
// ⚑ FIXED: candidate i is seeded at node ASSIGN[i], chosen so PHASE[ASSIGN[i]] == (2+i) mod 30 for all
//    120 (verified in exact integers, bijective). The oracle below then uses the TRUE integer n and
//    never consults PHASE, so agreement is real evidence.
module tb_sieve_mass;
  logic clk=0, rst=1, step=0, strike=0, seed_en=0;
  logic [6:0] seed_node=0;
  logic [4:0] seed_c7=0, seed_c11=0, seed_c13=0;
  logic [119:0] mark;
  logic [4:0] port_c7; logic [6:0] port_phase; logic port_mark;

  sieve_mass dut(.clk,.rst,.step,.strike,.seed_en,.seed_node,.seed_c7,.seed_c11,.seed_c13,
                 .mark,.port_c7,.port_phase,.port_mark);
  always #5 clk=~clk;

  logic [6:0] ASSIGN [0:119];
  int i, n, nd, surv, ref_surv, mismatch, fn;
  logic refmark;

  function automatic bit is_prime(input int v);
    if (v < 2) return 0;
    for (int d = 2; d*d <= v; d++) if (v % d == 0) return 0;
    return 1;
  endfunction

  initial begin
    $readmemh({`ICL_ROOT, "/sim144/rom_assign.hex"}, ASSIGN);
    $display("====== tb_sieve_mass : sieve state IN THE MASS MEMORY ======");
    $display("  phase is NOT stored -- it is the node's position in its tick orbit");
    repeat(2) @(posedge clk); rst=0; @(posedge clk);

    for (i=0; i<120; i++) begin
      n  = 2 + i;
      nd = ASSIGN[i];
      seed_en=1; seed_node=nd[6:0];
      seed_c7 = n % 7; seed_c11 = n % 11; seed_c13 = n % 13;
      @(posedge clk);
    end
    seed_en=0; @(posedge clk);

    strike=1; @(posedge clk); strike=0; #1;

    // INDEPENDENT ORACLE: true integer divisibility. Never consults PHASE.
    mismatch=0; surv=0; ref_surv=0; fn=0;
    for (i=0; i<120; i++) begin
      n  = 2 + i;
      nd = ASSIGN[i];
      refmark = (n%2==0)||(n%3==0)||(n%5==0)||(n%7==0)||(n%11==0)||(n%13==0);
      if (mark[nd] !== refmark) mismatch++;
      if (!mark[nd])   surv++;
      if (!refmark)    ref_surv++;
      if (is_prime(n) && mark[nd] && n>13) fn++;      // a prime wrongly struck
    end
    $display("  mark-lane mismatches vs INTEGER oracle = %0d", mismatch);
    $display("  survivors = %0d   oracle survivors = %0d", surv, ref_surv);
    $display("  FALSE NEGATIVES (primes >13 wrongly struck) = %0d", fn);

    step=1; @(posedge clk); step=0; #1;
    $display("  after one TICK: port c7=%0d phase=%0d mark=%0b  (the circulation IS the scan)",
             port_c7, port_phase, port_mark);

    $display("  VERDICT: %s",
      (mismatch==0 && fn==0) ? "PASS -- mass-memory sieve exact vs an independent integer oracle"
                             : "FAIL");
    $display("============================================================");
    $finish;
  end
endmodule
