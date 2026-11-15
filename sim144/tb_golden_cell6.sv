// tb_golden_cell6.sv -- the bench golden_cell6 did not have. Synthesized != verified;
// scaled_perm.sv was routed for months with no testbench and that is the trap.
//
//   A  SEAM ORACLE     after 1 tick every one of the 648 payload words equals the oracle.
//                      Oracle derived from golden_seam.sv in closed form: ca=a+b, cb=-b,
//                      across=(ca+cb, ca+2cb) = (a, a-b). ONE SUBTRACT per Z[phi] pair.
//   B  INVOLUTION      after 2 ticks the payload returns EXACTLY. T^2 = id.
//   C  WRITE PORT      write a value at a variable address, read it back.
//   D  OVF CONTROL     drive a-b past W bits and require ovf=1; drive a benign pair and
//                      require ovf=0. ⛔ A detector that never fires proves nothing.
//   E  LABELS          t=30 recall still exact -- the payload layer must not disturb it.
`timescale 1ns/1ps
module tb_golden_cell6;
  localparam int W=8, NB=7, NP=6, NSEAM=12;
  logic clk=0, enable=0;
  logic [2:0] rp; logic [6:0] rn; logic [NB-1:0] rd_q;
  logic [3:0] rpn, rpw; logic signed [W-1:0] pay_q;
  logic pay_we=0; logic [2:0] wpl=0; logic [3:0] wnd=0, wwd=0; logic signed [W-1:0] wdat=0;
  logic ovf;

  golden_cell6 #(.W(W), .NB(NB), .NP(NP), .CID(0), .NSEAM(NSEAM)) dut (
    .clk(clk), .enable(enable), .rd_plate(rp), .rd_node(rn), .rd_q(rd_q),
    .rd_pnode(rpn), .rd_pword(rpw), .pay_q(pay_q),
    .pay_we(pay_we), .pay_wplate(wpl), .pay_wnode(wnd), .pay_wword(wwd), .pay_wdata(wdat),
    .ovf(ovf));
  always #5 clk = ~clk;

  integer p,n,w,t,fails;
  integer seed0 [0:NP-1][0:NSEAM-1][0:8];
  integer ref1  [0:NP-1][0:NSEAM-1][0:8];
  integer got   [0:NP-1][0:NSEAM-1][0:8];

  function integer sx(input integer v);           // sign-extend W bits
    sx = (v & (1<<(W-1))) ? (v | (~((1<<W)-1))) : (v & ((1<<W)-1));
  endfunction

  task automatic read_payload;
    begin
      for (p=0;p<NP;p=p+1) for (n=0;n<NSEAM;n=n+1) for (w=0;w<9;w=w+1) begin
        rp=p[2:0]; rpn=n[3:0]; rpw=w[3:0];
        @(negedge clk); @(negedge clk); @(negedge clk);
        got[p][n][w] = sx(pay_q);
      end
    end
  endtask

  initial begin
    fails=0;
    // the RTL's initial block: pay = ((CID*NP+ip)*NSEAM*9 + jn*9 + kw)*7 + 1, truncated to W
    for (p=0;p<NP;p=p+1) for (n=0;n<NSEAM;n=n+1) for (w=0;w<9;w=w+1)
      seed0[p][n][w] = sx((((0*NP+p)*NSEAM*9 + n*9 + w)*7 + 1) & ((1<<W)-1));

    @(negedge clk);
    enable=0; read_payload();
    begin integer f; f=0;
      for (p=0;p<NP;p=p+1) for (n=0;n<NSEAM;n=n+1) for (w=0;w<9;w=w+1)
        if (got[p][n][w] !== seed0[p][n][w]) f=f+1;
      $display("seed check: %0d of %0d payload words match the FF-INIT rule", NP*NSEAM*9-f, NP*NSEAM*9);
      fails=fails+f;
    end

    // ---- A: one tick vs the closed-form seam oracle (a, a-b) per pair; word 8 passes through
    for (p=0;p<NP;p=p+1) for (n=0;n<NSEAM;n=n+1) begin
      for (w=0;w<4;w=w+1) begin
        ref1[p][n][2*w]   = seed0[p][n][2*w];                              // a unchanged
        ref1[p][n][2*w+1] = sx(seed0[p][n][2*w] - seed0[p][n][2*w+1]);     // b <- a-b
      end
      ref1[p][n][8] = seed0[p][n][8];                                      // scale passes through
    end
    enable=1; @(negedge clk); enable=0;
    read_payload();
    begin integer f; f=0;
      for (p=0;p<NP;p=p+1) for (n=0;n<NSEAM;n=n+1) for (w=0;w<9;w=w+1)
        if (got[p][n][w] !== ref1[p][n][w]) begin
          if (f<5) $display("FAIL A p%0d n%0d w%0d got=%0d want=%0d",
                            p,n,w,got[p][n][w],ref1[p][n][w]);
          f=f+1;
        end
      $display("A  one tick, all %0d payload words vs the seam oracle: %0d mismatches", NP*NSEAM*9, f);
      fails=fails+f;
    end

    // ---- B: involution -- a second tick must restore the seed
    enable=1; @(negedge clk); enable=0;
    read_payload();
    begin integer f; f=0;
      for (p=0;p<NP;p=p+1) for (n=0;n<NSEAM;n=n+1) for (w=0;w<9;w=w+1)
        if (got[p][n][w] !== seed0[p][n][w]) f=f+1;
      $display("B  T^2 = identity, all %0d words back to seed: %0d mismatches", NP*NSEAM*9, f);
      fails=fails+f;
    end

    // ---- C: write port
    wpl=3'd4; wnd=4'd7; wwd=4'd3; wdat=-8'sd55; pay_we=1; @(negedge clk); pay_we=0;
    rp=3'd4; rpn=4'd7; rpw=4'd3;
    @(negedge clk); @(negedge clk); @(negedge clk);
    $display("C  write port: wrote -55 at (p4,n7,w3), read back %0d  %s",
             sx(pay_q), (sx(pay_q)==-55) ? "OK" : "FAIL");
    if (sx(pay_q) !== -55) fails=fails+1;

    // ---- D: ovf controls.
    // ⛔ ovf = |node_ovf over ALL 72 nodes (6 plates x 12). My first attempt changed one
    //   node and expected ovf=0 -- impossible, since other nodes' seeds legitimately
    //   overflow at W=8. To test the NEGATIVE case every node must be benign, so zero the
    //   whole payload first: a-b = 0 everywhere, which cannot overflow.
    pay_we=1;
    for (p=0;p<NP;p=p+1) for (n=0;n<NSEAM;n=n+1) for (w=0;w<9;w=w+1) begin
      wpl=p[2:0]; wnd=n[3:0]; wwd=w[3:0]; wdat='0; @(negedge clk);
    end
    pay_we=0; @(negedge clk); @(negedge clk);
    $display("D  ovf with the ENTIRE payload zeroed (a-b=0 at all 72 nodes): ovf=%0d  %s",
             ovf, ovf ? "FAIL -- false positive" : "OK");
    if (ovf) fails=fails+1;
    // now make exactly ONE pair overflow
    wpl=3'd0; wnd=4'd0; wwd=4'd0; wdat=8'sd100; pay_we=1; @(negedge clk);
    wwd=4'd1; wdat=-8'sd100;                              @(negedge clk); pay_we=0;
    @(negedge clk); @(negedge clk);
    $display("   ovf with ONE pair a=100 b=-100 (a-b=200, past 8-bit signed): ovf=%0d  %s",
             ovf, ovf ? "[CONTROL FIRED]" : "[CONTROL DEAD -- ovf is useless]");
    if (!ovf) fails=fails+1;

    // ---- E: labels undisturbed -- 30 ticks must recall
    begin integer l0 [0:NP*120-1]; integer f;
      enable=0;
      for (p=0;p<NP;p=p+1) for (n=0;n<120;n=n+1) begin
        rp=p[2:0]; rn=n[6:0]; @(negedge clk); @(negedge clk); @(negedge clk);
        l0[p*120+n] = rd_q;
      end
      enable=1; for (t=1;t<=30;t=t+1) @(negedge clk); enable=0;
      f=0;
      for (p=0;p<NP;p=p+1) for (n=0;n<120;n=n+1) begin
        rp=p[2:0]; rn=n[6:0]; @(negedge clk); @(negedge clk); @(negedge clk);
        if (rd_q !== l0[p*120+n][NB-1:0]) f=f+1;
      end
      $display("E  labels: t=30 recall over %0d nodes: %0d mismatches", NP*120, f);
      fails=fails+f;
    end

    $display("");
    if (fails==0) $display("RESULT: GOLDEN CELL ALL PASS -- seam oracle, involution, write port, ovf control, labels");
    else          $display("RESULT: %0d FAILURES", fails);
    $finish;
  end
endmodule
