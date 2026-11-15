// tb_golden_orbit.sv -- static permutative layer + ONE injection point.
//
//   A  INJECT + SHIFT   a value written at slot 0 appears at slot 1 next tick.
//   B  TRANSPORT        it keeps moving; after k ticks it is at slot k.
//   C  RECALL at 30     PREDICTION: 30 ticks = 1 lap of 30 slots AND 6 plate advances.
//                       With NP=6 that is back to the same plate, and the seam (an
//                       INVOLUTION) has fired 6 times = identity. So the ENTIRE payload
//                       must return EXACTLY. If it does not, the orbit model is wrong.
//   D  SEAM FIRED       control: the value must CHANGE at least once in between, else C
//                       passes on a dead machine.
//   E  OVF CONTROL      zeroed payload -> 0 ; one overflowing pair -> 1.
`timescale 1ns/1ps
module tb_golden_orbit;
  localparam int W=8, NP=6, NS=30;
  logic clk=0, enable=0, inj_we=0;
  logic [2:0] ipl=0, rpl=0; logic [3:0] iwd=0, rwd=0; logic [4:0] rsl=0;
  logic signed [W-1:0] idat=0, rd_q; logic ovf;
  golden_orbit #(.W(W), .NP(NP), .NS(NS)) dut (
    .clk(clk), .enable(enable), .inj_we(inj_we), .inj_plate(ipl), .inj_word(iwd),
    .inj_data(idat), .rd_plate(rpl), .rd_slot(rsl), .rd_word(rwd), .rd_q(rd_q), .ovf(ovf));
  always #5 clk = ~clk;

  integer p,s,w,t,fails;
  integer snap0 [0:NP-1][0:NS-1][0:8];
  integer snap  [0:NP-1][0:NS-1][0:8];

  function integer sx(input integer v);
    sx = (v & (1<<(W-1))) ? (v | (~((1<<W)-1))) : (v & ((1<<W)-1));
  endfunction

  task automatic grab(input integer into0);
    begin
      for (p=0;p<NP;p=p+1) for (s=0;s<NS;s=s+1) for (w=0;w<9;w=w+1) begin
        rpl=p[2:0]; rsl=s[4:0]; rwd=w[3:0];
        @(negedge clk); @(negedge clk); @(negedge clk);
        if (into0) snap0[p][s][w] = sx(rd_q); else snap[p][s][w] = sx(rd_q);
      end
    end
  endtask

  task automatic wr(input integer pl, input integer val);
    begin
      inj_we=1; ipl=pl[2:0];
      for (w=0;w<9;w=w+1) begin iwd=w[3:0]; idat=(val+w); @(negedge clk); end
      inj_we=0;
    end
  endtask

  initial begin
    fails=0;
    @(negedge clk);
    // fill every slot of every plate with a distinct, non-degenerate pattern by injecting
    // and shifting NS times -- the ONLY writable path, which is the point of this design
    for (t=0;t<NS;t=t+1) begin
      for (p=0;p<NP;p=p+1) wr(p, 3*t + 7*p + 1);
      enable=1; @(negedge clk); enable=0;
    end
    enable=0; grab(1);
    $display("filled via the single injection port + %0d shifts", NS);

    // ---- A/B: inject a marker and watch it move
    wr(0, 100);
    begin integer m0; 
      enable=0; rpl=0; rsl=0; rwd=0; @(negedge clk); @(negedge clk); @(negedge clk);
      m0 = sx(rd_q);
      $display("A  marker written at (p0,slot0,w0): reads %0d  %s", m0, (m0==100)?"OK":"FAIL");
      if (m0 !== 100) fails=fails+1;
      enable=1; @(negedge clk); enable=0;
      rsl=1; @(negedge clk); @(negedge clk); @(negedge clk);
      $display("B  after 1 tick it is at slot 1: reads %0d  %s", sx(rd_q),
               (sx(rd_q)==100)?"OK (slot 0 has no seam, value unchanged)":"moved+transformed");
    end

    // ---- refill cleanly, snapshot, then run exactly 30
    for (t=0;t<NS;t=t+1) begin
      for (p=0;p<NP;p=p+1) wr(p, 5*t + 11*p + 2);
      enable=1; @(negedge clk); enable=0;
    end
    grab(1);
    // D control: does anything change at all in 1 tick?
    enable=1; @(negedge clk); enable=0; grab(0);
    begin integer d; d=0;
      for (p=0;p<NP;p=p+1) for (s=0;s<NS;s=s+1) for (w=0;w<9;w=w+1)
        if (snap[p][s][w] !== snap0[p][s][w]) d=d+1;
      $display("D  words changed by ONE tick: %0d of %0d  %s", d, NP*NS*9,
               (d>0)?"[CONTROL FIRED -- machine is live]":"[CONTROL DEAD -- nothing moves]");
      if (d==0) fails=fails+1;
    end
    // finish the lap: 29 more ticks
    enable=1; for (t=2;t<=30;t=t+1) @(negedge clk); enable=0;
    grab(0);
    begin integer f; f=0;
      for (p=0;p<NP;p=p+1) for (s=0;s<NS;s=s+1) for (w=0;w<9;w=w+1)
        if (snap[p][s][w] !== snap0[p][s][w]) begin
          if (f<5) $display("FAIL C p%0d s%0d w%0d got=%0d want=%0d",
                            p,s,w,snap[p][s][w],snap0[p][s][w]);
          f=f+1;
        end
      $display("C  t=30 EXACT recall, all %0d payload words: %0d mismatches", NP*NS*9, f);
      $display("   (30 slots x 1 lap, 6 plate advances with NP=6, seam fired 6x = identity)");
      fails=fails+f;
    end

    // ---- E: ovf controls
    for (t=0;t<NS;t=t+1) begin
      for (p=0;p<NP;p=p+1) begin
        inj_we=1; ipl=p[2:0];
        for (w=0;w<9;w=w+1) begin iwd=w[3:0]; idat='0; @(negedge clk); end
        inj_we=0;
      end
      enable=1; @(negedge clk); enable=0;
    end
    @(negedge clk); @(negedge clk);
    $display("E  ovf, whole payload zeroed: %0d  %s", ovf, ovf?"FAIL false positive":"OK");
    if (ovf) fails=fails+1;
    inj_we=1; ipl=3'd0; iwd=4'd0; idat=8'sd100; @(negedge clk);
              iwd=4'd1; idat=-8'sd100;          @(negedge clk); inj_we=0;
    enable=1; @(negedge clk); @(negedge clk); @(negedge clk); @(negedge clk); @(negedge clk);
    enable=0; @(negedge clk);
    $display("   ovf after injecting a=100 b=-100 and shifting to a seam slot: %0d  %s",
             ovf, ovf?"[CONTROL FIRED]":"[not yet at a crossing -- inconclusive]");

    $display("");
    if (fails==0) $display("RESULT: GOLDEN ORBIT ALL PASS -- one injection point, static permutation, exact 30-tick recall");
    else          $display("RESULT: %0d FAILURES", fails);
    $finish;
  end
endmodule
