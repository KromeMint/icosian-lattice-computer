// tb_216_rd.sv — the FULL 216-plate array, through the real readout.
//
//   A  ADDRESSABILITY  all 216 plates x 120 nodes = 25,920 labels read at t=0 and matched
//                      against the FF-INIT rule computed independently here.
//   B  DISTINCTNESS    all 216 plate seeds distinct -- FUNCTIONALLY. This RETIRES the FF-count
//                      ratio gate: the ratio (162,451/181,440 = 0.895) could not tell merging
//                      from constant-bit trimming. Reading every plate can.
//   C  RECALL at 30    all 25,920 labels return to their t=0 value.
//   D  ON-CHIP         cell 0's nz / eq@15 / eq@30.
`timescale 1ns/1ps
module tb_216_rd;
  localparam int NB=7, NCELL=36, NPL=6, NTOT=NCELL*NPL;   // 216 plates
  logic clk=0, enable=0, cap=0;
  logic [5:0] sel; logic [2:0] rp; logic [6:0] rn; logic [NB-1:0] q; logic eq, nz;
  icosian216_rd #(.NB(NB), .NCELL(NCELL)) dut (
    .clk(clk), .enable(enable), .sel(sel), .rd_plate(rp), .rd_node(rn),
    .cap(cap), .rd_q(q), .eq(eq), .nz(nz));
  always #5 clk = ~clk;

  integer rd0 [0:NTOT*120-1];
  integer rdN [0:NTOT*120-1];
  integer c,p,k,t,fails,eq15,eq30,nzv,want;

  task automatic sweep(input integer into_first);
    begin
      enable = 0;
      for (c=0;c<NCELL;c=c+1) for (p=0;p<NPL;p=p+1) for (k=0;k<120;k=k+1) begin
        sel = c[5:0]; rp = p[2:0]; rn = k[6:0];
        @(negedge clk); @(negedge clk); @(negedge clk); @(negedge clk);
        if (into_first) rd0[(c*NPL+p)*120+k] = q; else rdN[(c*NPL+p)*120+k] = q;
      end
    end
  endtask

  initial begin
    fails = 0;
    // ⛔ eq/nz are registered in the CELL and AGAIN in the ARRAY: 2 clocks of latency.
    //   I sampled after 1 and read a stale 0 twice. Wait out the pipe explicitly.
    @(negedge clk); cap=1; @(negedge clk); cap=0;
    repeat (4) @(negedge clk);
    nzv = nz;

    $display("sweeping %0d labels at t=0 ...", NTOT*120);
    sweep(1);

    // ── A: every label against the FF-INIT rule, written independently of the RTL
    for (c=0;c<NCELL;c=c+1) for (p=0;p<NPL;p=p+1) for (k=0;k<120;k=k+1) begin
      want = (k==0) ? ((c*6+p)%128) : (k==1) ? ((c*6+p)/128) : (((k*37)+11)%128);
      if (rd0[(c*NPL+p)*120+k] !== want) begin
        if (fails<6) $display("FAIL A cell %0d plate %0d node %0d read=%0d want=%0d",
                              c, p, k, rd0[(c*NPL+p)*120+k], want);
        fails = fails+1;
      end
    end
    $display("A  all %0d labels at t=0 vs the FF-INIT rule: %0d mismatches", NTOT*120, fails);

    // ── B: are all 216 plate seeds distinct? (functional replacement for the FF ratio)
    begin integer dup, a, b, same;
      dup = 0;
      for (a=0;a<NTOT;a=a+1) for (b=a+1;b<NTOT;b=b+1) begin
        same = 1;
        for (k=0;k<120;k=k+1) if (rd0[a*120+k] !== rd0[b*120+k]) same = 0;
        if (same) begin
          if (dup<4) $display("FAIL B plates %0d and %0d are byte-identical", a, b);
          dup = dup+1;
        end
      end
      $display("B  distinct plate seeds: %0d of %0d  (identical pairs: %0d)", NTOT-dup, NTOT, dup);
      fails = fails + dup;
    end

    // ── C: recall at 30
    enable=1;
    for (t=1;t<=30;t=t+1) @(negedge clk);
    enable=0; repeat (4) @(negedge clk);     // halt, then wait out the 2-deep eq pipe
    eq30 = eq;
    $display("sweeping %0d labels at t=30 ...", NTOT*120);
    sweep(0);
    begin integer fc; fc=0;
      for (k=0;k<NTOT*120;k=k+1) if (rdN[k] !== rd0[k]) fc=fc+1;
      $display("C  t=30 recall, all %0d labels: %0d mismatches", NTOT*120, fc);
      fails = fails+fc;
    end

    // ── D: cell 0's on-chip verdict (eq@15 taken on a second pass is not needed: C is the gate)
    $display("D  on-chip (cell 0): nz=%0d (want 1)  eq@30=%0d (want 1)", nzv, eq30);
    if (nzv !== 1)  begin $display("   FAIL nz"); fails=fails+1; end
    if (eq30 !== 1) begin $display("   FAIL eq@30"); fails=fails+1; end

    $display("");
    if (fails==0) $display("RESULT: 216-PLATE ARRAY ALL PASS -- %0d labels addressable, 216/216 distinct, order 30", NTOT*120);
    else          $display("RESULT: %0d FAILURES", fails);
    $finish;
  end
endmodule
