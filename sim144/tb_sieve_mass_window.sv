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
// THE NATIVE SCALING AXIS IS TIME, NOT PLATES.
// RECURRENCE_SIEVE_SPEC: "a FIXED set of 8 cells... the window is just the tick count -- larger
// window, NO logic growth." So the test is NOT "add plates" (the spatial mistake, flagged twice) --
// it is: seed once, then alternate TICK and STRIKE, and check each successive window against an
// independent integer oracle. Same 120 cells, unbounded window.
module tb_sieve_mass_window;
  logic clk=0, rst=1, step=0, strike=0, seed_en=0;
  logic [6:0] seed_node=0;
  logic [4:0] seed_c7=0, seed_c11=0, seed_c13=0;
  logic [119:0] mark;
  logic [4:0] port_c7; logic [6:0] port_phase; logic port_mark;
  logic [120*5-1:0] st_c7, st_c11, st_c13;
  sieve_mass dut(.clk,.rst,.step,.strike,.seed_en,.seed_node,.seed_c7,.seed_c11,.seed_c13,
                 .mark,.port_c7,.port_phase,.port_mark,.st_c7,.st_c11,.st_c13);
  always #5 clk=~clk;
  logic [6:0] ASSIGN [0:119];
  logic [6:0] PHASE  [0:119];
  int i,w,n,nd,mism,tot_mism,fn,tot_fn,surv;
  logic refm;
  initial begin
    $readmemh({`ICL_ROOT, "/sim144/rom_assign.hex"}, ASSIGN);
    $readmemh({`ICL_ROOT, "/sim144/rom_phase.hex"}, PHASE);
    $display("===== WINDOW SCALING BY TICKING, NOT BY PLATES =====");
    repeat(2) @(posedge clk); rst=0; @(posedge clk);
    for (i=0;i<120;i++) begin
      n=2+i; nd=ASSIGN[i];
      seed_en=1; seed_node=nd[6:0];
      seed_c7=n%7; seed_c11=n%11; seed_c13=n%13;
      @(posedge clk);
    end
    seed_en=0; @(posedge clk);
    tot_mism=0; tot_fn=0;
    for (w=0; w<5; w++) begin
      strike=1; @(posedge clk); strike=0; #1;
      mism=0; fn=0; surv=0;
      for (i=0;i<120;i++) begin
        n  = 2 + i + w*30;              // one tick advances every residue by +1; 30 ticks per window step
        nd = ASSIGN[i];
        refm = (n%2==0)||(n%3==0)||(n%5==0)||(n%7==0)||(n%11==0)||(n%13==0);
        if (w>0 && mark[nd]!==refm) mism++;     // w=0 is the seeded window
        if (!mark[nd]) surv++;
      end
      $display("  window %0d  [%0d,%0d)  survivors %0d  mismatches vs oracle %0d",
               w, 2+w*30, 2+w*30+120, surv, mism);
      tot_mism += mism;
      // advance 30 ticks = one window step
      for (i=0;i<30;i++) begin step=1; @(posedge clk); step=0; @(posedge clk); end
    end
    $display("  TOTAL mismatches across windows 1..4 : %0d", tot_mism);
    $display("  VERDICT: %s", (tot_mism==0)?"PASS -- the window scales by TICKING, no added hardware":"FAIL");
    $display("====================================================");
    $finish;
  end
endmodule
