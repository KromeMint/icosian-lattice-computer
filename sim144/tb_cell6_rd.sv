// tb_cell6_rd.sv — benches the CELL through the REAL readout, and proves the old one was blind.
//
//   A  READOUT FIDELITY  every one of the 720 nodes at t=0 reads its FF-INIT seed value.
//   A' NEGATIVE CONTROL  the same comparison against a shifted index MUST mismatch.
//   B  FOLD at 15        state(15) = state(0) o p15, p15 a FREE involution. Via rd_q.
//   C  RECALL at 30      state(30) == state(0), node by node. Via rd_q.
//   D  ON-CHIP VERDICT   nz=1, eq@15=0 (the engine moved), eq@30=1 (it came home).
//   E  WHAT THE OLD OBSERVABLE COULD SEE. ^sq[plate] is invariant under ANY permutation that
//                        preserves a plate's value multiset -- i.e. all 108 plate-local routes.
//                        It can only witness SEAM traffic, and it folds 840 bits into 7. It is
//                        NOT constant in time (the seam moves values between plates), so this
//                        prints the three values rather than asserting equality: the point is
//                        that it cannot verify a permutation, not that it never changes.
`timescale 1ns/1ps
module tb_cell6_rd;
  localparam int NB=7, NP=6, N=NP*120;
  logic clk=0, enable=0, cap=0;
  logic [2:0] rp; logic [6:0] rn; logic [NB-1:0] q; logic eq, nz;
  scaled_perm_coupled_rd #(.NP(NP), .NB(NB), .CID(0), .SELFCHK(1)) dut (
    .clk(clk), .enable(enable), .rd_plate(rp), .rd_node(rn), .rd_q(q),
    .cap(cap), .eq(eq), .nz(nz));
  always #5 clk = ~clk;

  integer rsrc[0:119], rdst[0:119], rx[0:119];
  integer perm[0:N-1], st0[0:N-1], ref_s[0:N-1], tmp[0:N-1], p15[0:N-1];
  integer i,p,k,t,fails,eq15,eq30,nzv;
  integer rdv[0:N-1];
  integer x0,x15,x30;

  task automatic sweep;            // freeze and read all 720 nodes into rdv
    begin
      enable = 0;
      for (p=0;p<NP;p=p+1) for (k=0;k<120;k=k+1) begin
        rp = p[2:0]; rn = k[6:0];
        @(negedge clk); @(negedge clk); @(negedge clk);
        rdv[p*120+k] = q;
      end
    end
  endtask

  initial begin
    $readmemh("route_src.hex", rsrc); $readmemh("route_dst.hex", rdst); $readmemh("route_x.hex", rx);
    fails=0;
    for (i=0;i<N;i=i+1) perm[i]=-1;
    for (p=0;p<NP;p=p+1) for (k=0;k<120;k=k+1)
      perm[p*120+rsrc[k]] = ((rx[k] ? ((p+1)%NP) : p)*120) + rdst[k];
    for (i=0;i<N;i=i+1) if (perm[i]<0) begin $display("FAIL route table hole at %0d", i); fails=fails+1; end

    // the oracle's t=0 state = the RTL's FF INIT rule, written independently here
    for (p=0;p<NP;p=p+1) for (k=0;k<120;k=k+1)
      st0[p*120+k] = (k==0) ? ((0*6+p)%128) : (k==1) ? ((0*6+p)/128) : (((k*37)+11)%128);

    @(negedge clk);
    cap = 1; @(negedge clk); cap = 0; @(negedge clk);   // latch the shadow at t=0
    nzv = nz;

    // ── A: readout fidelity at t=0
    sweep();
    for (i=0;i<N;i=i+1) if (rdv[i] !== st0[i]) begin
      if (fails<6) $display("FAIL A node %0d (plate %0d slot %0d) read=%0d want=%0d",
                            i, i/120, i%120, rdv[i], st0[i]);
      fails=fails+1;
    end
    $display("A  readout fidelity, all %0d nodes at t=0 vs the FF-INIT rule: %0d mismatches", N, fails);

    // ── A': NEGATIVE CONTROL -- the same data against a shifted index must NOT match
    begin integer nc; nc=0;
      for (i=0;i<N;i=i+1) if (rdv[i] !== st0[(i+1)%N]) nc=nc+1;
      $display("A' negative control (compare against index+1): %0d mismatches  %s",
               nc, (nc>0) ? "[CONTROL FIRED]" : "[CONTROL DEAD -- A IS VACUOUS]");
      if (nc==0) fails=fails+1;
    end

    // the old blind observable at t=0
    x0=0; for (k=0;k<120;k=k+1) x0 = x0 ^ rdv[k];

    // ── advance the oracle and the DUT to t=15
    for (i=0;i<N;i=i+1) ref_s[i]=st0[i];
    enable=1;
    for (t=1;t<=15;t=t+1) begin
      @(negedge clk);
      for (i=0;i<N;i=i+1) tmp[perm[i]]=ref_s[i];
      for (i=0;i<N;i=i+1) ref_s[i]=tmp[i];
    end
    enable=0; @(negedge clk);        // eq is registered: halt, then let the compare retire
    eq15 = eq;
    sweep();
    begin integer fb; fb=0;
      for (i=0;i<N;i=i+1) if (rdv[i] !== ref_s[i]) fb=fb+1;
      $display("B  t=15 all %0d nodes vs reference: %0d mismatches", N, fb);
      fails=fails+fb;
    end
    x15=0; for (k=0;k<120;k=k+1) x15 = x15 ^ rdv[k];

    // is the t=15 map a free involution on the 720 slots?
    begin integer inv, fre;
      for (i=0;i<N;i=i+1) p15[i]=i;
      for (t=0;t<15;t=t+1) begin
        for (i=0;i<N;i=i+1) tmp[perm[i]]=p15[i];
        for (i=0;i<N;i=i+1) p15[i]=tmp[i];
      end
      inv=1; fre=1;
      for (i=0;i<N;i=i+1) begin
        if (p15[p15[i]] !== i) inv=0;
        if (p15[i] === i)      fre=0;
      end
      $display("   fold at 15: involution=%0d free=%0d  %s", inv, fre,
               (inv&&fre) ? "(the antipode signature)" : "(NOT the antipode)");
      if (!(inv&&fre)) fails=fails+1;
    end

    // ── C: recall at 30
    enable=1;
    for (t=16;t<=30;t=t+1) @(negedge clk);
    enable=0; @(negedge clk);        // same: sampling on the edge that made state(30) reads state(29)
    eq30 = eq;
    sweep();
    begin integer fc; fc=0;
      for (i=0;i<N;i=i+1) if (rdv[i] !== st0[i]) fc=fc+1;
      $display("C  t=30 recall to t=0, all %0d nodes: %0d mismatches", N, fc);
      fails=fails+fc;
    end
    x30=0; for (k=0;k<120;k=k+1) x30 = x30 ^ rdv[k];

    // ── D: the on-chip verdict
    $display("D  on-chip verdict: nz=%0d (want 1)  eq@15=%0d (want 0)  eq@30=%0d (want 1)",
             nzv, eq15, eq30);
    if (nzv !== 1) begin $display("   FAIL nz: FF INIT did not survive"); fails=fails+1; end
    if (eq15 !== 0) begin $display("   FAIL eq@15: engine did not move -- a stuck machine reads 1"); fails=fails+1; end
    if (eq30 !== 1) begin $display("   FAIL eq@30: no recall"); fails=fails+1; end

    // ── E: why the old probe was a ritual
    $display("E  OLD observable ^sq[plate0] at t=0,15,30: %0d %0d %0d", x0, x15, x30);
    $display("   (7 bits folded from 840; invariant under all 108 plate-local routes --");
    $display("    it witnesses seam traffic only and cannot verify a permutation)");

    $display("");
    if (fails==0) $display("RESULT: ALL PASS -- real readout, order 30, free fold at 15, on-chip verdict");
    else          $display("RESULT: %0d FAILURES", fails);
    $finish;
  end
endmodule
