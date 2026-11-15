`timescale 1ns/1ps
// WHAT DOES `tick_cpu`'s res_diff ACTUALLY REPORT AS A FUNCTION OF LAG?
//
// Found 031015Z while controlling tick_cpu_fixlag: K=3 and K=15 BOTH read res_diff=120. That is not
// a defect -- the tick is four disjoint 30-cycles, so C^k fixes a node only when 30|k, hence NO node
// is fixed for any k in 1..29 and the full-state Hamming distance is 120 at every nonzero lag.
// ⇒ The implication is a READOUT implication: res_diff may be BLIND to which lag is applied.
//
// This sweeps k = 0..15 and PRINTS THE NUMBERS. No conclusions in the display strings.
// PREDICTION, STATED IN PROSE BEFORE THE RUN:
//   no injection : diff(0) = 0,  diff(k>=1) = 120 for all 15
//   one injection: diff(0) = 1,  diff(k>=1) = 119 or 120
// If that is the curve, the readout SATURATES: it carries ~1 bit about the lag, not a fringe.
module tb_lag_sweep;
  localparam int NB=7;
  logic [120*NB-1:0] seed;
  genvar n; generate for (n=0;n<120;n=n+1) assign seed[n*NB +: NB]=n[NB-1:0]; endgenerate

  // base = seed ; inj = seed with node 0 overwritten to 127
  logic [120*NB-1:0] base_s, inj_s;
  always_comb begin
      base_s = seed;
      inj_s  = seed;
      inj_s[0*NB +: NB] = 7'd127;
  end

  logic [120*NB-1:0] lag_of_base [0:15];
  generate
    for (n=0;n<16;n=n+1) begin : L
      lag_barrel_const #(.NB(NB),.KMAX(16),.K(n)) u (.s0(base_s),.sk(lag_of_base[n]));
    end
  endgenerate

  function automatic int hd(logic [120*NB-1:0] x, logic [120*NB-1:0] y);
      int c; c = 0;
      for (int m=0;m<120;m++) if (x[m*NB +: NB] !== y[m*NB +: NB]) c++;
      return c;
  endfunction

  int d_clean [0:15];
  int d_inj   [0:15];
  int distinct_clean, distinct_inj;
  initial begin
      #1;
      for (int k=0;k<16;k++) begin
          d_clean[k] = hd(base_s, lag_of_base[k]);
          d_inj[k]   = hd(inj_s,  lag_of_base[k]);
      end
      $write("lag          :"); for (int k=0;k<16;k++) $write("%4d", k);        $write("\n");
      $write("diff NO inj  :"); for (int k=0;k<16;k++) $write("%4d", d_clean[k]); $write("\n");
      $write("diff 1 inject:"); for (int k=0;k<16;k++) $write("%4d", d_inj[k]);   $write("\n");

      // how many DISTINCT values does each curve take? that is the information content, in values.
      distinct_clean = 0; distinct_inj = 0;
      for (int k=0;k<16;k++) begin
          bit seen; seen = 0;
          for (int j=0;j<k;j++) if (d_clean[j]==d_clean[k]) seen = 1;
          if (!seen) distinct_clean++;
      end
      for (int k=0;k<16;k++) begin
          bit seen; seen = 0;
          for (int j=0;j<k;j++) if (d_inj[j]==d_inj[k]) seen = 1;
          if (!seen) distinct_inj++;
      end
      $display("distinct values over 16 lags: NO inj = %0d , 1 inject = %0d", distinct_clean, distinct_inj);
      $finish;
  end
endmodule
