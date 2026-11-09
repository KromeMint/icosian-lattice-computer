`timescale 1ns/1ps
module tb_fib_lane;
  localparam int W=`WPAR, NL=4, NC=30;
  `include "fib_lane_vectors.vh"
  logic clk=0, rst=1; logic [1:0] op=0, lane=0;
  logic signed [W-1:0] sa=0, sb=0, ha, hb, ta, tb_;
  logic [$clog2(NC+1)-1:0] ln;
  logic [NL-1:0] ovf;
  always #5 clk=~clk;
  fib_lane_shift #(.W(W),.NL(NL),.NC(NC)) dut (.clk(clk),.rst(rst),.op(op),.lane(lane),
    .seed_a(sa),.seed_b(sb),.head_a0(ha),.head_b0(hb),.tail_a0(ta),.tail_b0(tb_),
    .len0(ln),.ovf_lane(ovf));
  int stepmis=0, backmis=0, satmis=0, seedmis=0, n=0;
  initial begin
    repeat(3) @(negedge clk); rst=0; @(negedge clk);
    // ---- SEED phi^0 = (1,0)
    sa=20'sd1; sb=20'sd0; op=2'd1; @(negedge clk); op=2'd0; @(negedge clk);
    if (ha!==PA[0] || hb!==PB[0] || ln!==1) seedmis++;
    $display("FL_SEED head=(%0d,%0d) exp=(%0d,%0d) len=%0d", ha,hb,PA[0],PB[0],ln);
    // ---- STEP: the head must walk the Fibonacci pairs
    for (int k=1; k<=NC-1; k++) begin
      op=2'd2; @(negedge clk); op=2'd0; @(negedge clk); n++;
      if (ha!==PA[k] || hb!==PB[k]) begin
        stepmis++;
        if (stepmis<3) $display("FL_STEP MISMATCH k=%0d got=(%0d,%0d) exp=(%0d,%0d)",
                                k,ha,hb,PA[k],PB[k]);
      end
    end
    $display("FL_STEP steps=%0d mismatches=%0d len=%0d", n, stepmis, ln);
    // ---- ⛔ SATURATION: at len==NC the head must FREEZE, not wrap
    begin
      logic signed [W-1:0] fa, fb;
      fa=ha; fb=hb;
      for (int s=0; s<5; s++) begin
        op=2'd2; @(negedge clk); op=2'd0; @(negedge clk);
        if (ha!==fa || hb!==fb) satmis++;
      end
      $display("FL_SAT len=%0d head_moved_after_full=%0d (must be 0)", ln, satmis);
    end
    // ---- BACK must retrace the ladder exactly
    for (int k=NC-2; k>=0; k--) begin
      op=2'd3; @(negedge clk); op=2'd0; @(negedge clk);
      if (ha!==PA[k] || hb!==PB[k]) begin
        backmis++;
        if (backmis<3) $display("FL_BACK MISMATCH k=%0d got=(%0d,%0d) exp=(%0d,%0d)",
                                k,ha,hb,PA[k],PB[k]);
      end
    end
    $display("FL_BACK mismatches=%0d  len=%0d", backmis, ln);
    $display("FL_SEEDCHK mismatches=%0d", seedmis);
    $display("FL_OVF lane_flags=%b (phi^29 fits in 20 b, so 0 expected)", ovf);
    $finish;
  end
endmodule
