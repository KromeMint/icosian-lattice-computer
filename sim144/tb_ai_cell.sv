// tb_ai_cell.sv -- does the MAC layer compute the right Z[phi] dot product off the tap?
//   A  the MAC output equals an exact Z[phi] oracle built from the OBSERVED tap values
//      and the compile-time weights, every tick for 60 ticks.
//   B  control: the same oracle with one weight changed must DISAGREE.
//   C  the engine underneath still has period 30 on both taps.
`timescale 1ns/1ps
module tb_ai_cell;
  localparam int NB=7, W=8, NP=6, NS=30, NORB=4, NPAIR=1, NW=2*NPAIR+1, NLANE=16;
  logic clk=0, en=0, lw=0, iw=0;
  logic [2:0] lpl=0, ipl=0; logic [1:0] lorb=0; logic [3:0] iwd=0;
  logic [NB-1:0] ldat=0; logic signed [W-1:0] idat=0;
  logic [NP*NORB*NB-1:0] lab_tap; logic [NP*NW*W-1:0] pay_tap;
  logic signed [W-1:0] mac_a, mac_b; logic ovf;
  golden216_ai_cell #(.NB(NB),.W(W),.NP(NP),.NS(NS),.NORB(NORB),.NPAIR(NPAIR),
                      .CID(0),.NLANE(NLANE)) dut (
    .clk(clk),.enable(en),.lab_we(lw),.lab_plate(lpl),.lab_orbit(lorb),.lab_data(ldat),
    .inj_we(iw),.inj_plate(ipl),.inj_word(iwd),.inj_data(idat),
    .lab_tap(lab_tap),.pay_tap(pay_tap),.mac_a(mac_a),.mac_b(mac_b),.ovf(ovf));
  always #5 clk = ~clk;

  // the same constant weights the RTL bakes in
  localparam int CA [0:15] = '{ 1,-1, 2, 0, 1, 3,-2, 1, 0,-3, 2, 1,-1, 4, 0,-2};
  localparam int CB [0:15] = '{ 1, 2,-1, 1, 3,-1, 2, 0,-2, 1, 1,-3, 4, 0, 2, 1};
  integer t,k,p,fails,agree,disagree;
  integer xa,xb,oa,ob,ga,gb;
  integer la_prev [0:NP*NW-1];

  function integer sx(input integer v);
    sx = (v & (1<<(W-1))) ? (v | (~((1<<W)-1))) : (v & ((1<<W)-1));
  endfunction

  initial begin
    fails=0; agree=0; disagree=0;
    @(negedge clk);
    // fill both layers through the single ports
    for (t=0;t<NS;t=t+1) begin
      lw=1; iw=1;
      for (p=0;p<NP;p=p+1) begin
        lpl=p[2:0]; ipl=p[2:0];
        for (k=0;k<NORB;k=k+1) begin lorb=k[1:0]; ldat=(5*t+3*k+p+1); @(negedge clk); end
        for (k=0;k<NW;k=k+1)   begin iwd=k[3:0];  idat=(9*t+7*k+2*p+3); @(negedge clk); end
      end
      lw=0; iw=0; en=1; @(negedge clk); en=0;
    end
    @(negedge clk); @(negedge clk);

    // ---- A: compare the MAC against an exact oracle over the OBSERVED tap, 60 ticks ----
    for (t=0;t<60;t=t+1) begin
      // snapshot the tap as the RTL's MAC sees it THIS cycle
      for (k=0;k<NP*NW;k=k+1) la_prev[k] = sx(pay_tap[k*W +: W]);
      en=1; @(negedge clk); en=0;          // mac_* registers the combinational result
      @(negedge clk);
      oa=0; ob=0;
      for (k=0;k<NLANE;k=k+1) begin
        xa = la_prev[(k % NP)*NW + 0];
        xb = la_prev[(k % NP)*NW + 1];
        oa = oa + (xa*CA[k] + xb*CB[k]);
        ob = ob + (xa*CB[k] + xb*CA[k] + xb*CB[k]);
      end
      ga = sx(mac_a); gb = sx(mac_b);
      if (ga === sx(oa) && gb === sx(ob)) agree = agree + 1;
      else begin
        if (disagree<4) $display("MISMATCH t=%0d got=(%0d,%0d) want=(%0d,%0d)",
                                 t, ga, gb, sx(oa), sx(ob));
        disagree = disagree + 1;
      end
    end
    $display("A  MAC vs exact Z[phi] oracle over 60 ticks: %0d agree, %0d disagree",
             agree, disagree);
    fails = fails + disagree;

    // ---- B: control -- oracle with one weight bumped must disagree ----
    begin integer nd; nd=0;
      for (k=0;k<NP*NW;k=k+1) la_prev[k] = sx(pay_tap[k*W +: W]);
      oa=0;
      for (k=0;k<NLANE;k=k+1) begin
        xa = la_prev[(k % NP)*NW + 0]; xb = la_prev[(k % NP)*NW + 1];
        oa = oa + (xa*(CA[k] + (k==0?1:0)) + xb*CB[k]);
      end
      if (sx(oa) !== sx(mac_a)) nd = 1;
      $display("B  control, oracle with weight[0] bumped by 1: %s",
               nd ? "DISAGREES [CONTROL FIRED]" : "still agrees [CONTROL DEAD]");
      if (!nd) fails = fails + 1;
    end

    // ---- C: engine period 30 under the MAC layer ----
    begin integer l1 [0:NS-1]; integer p1 [0:NS-1]; integer f;
      for (t=0;t<NS;t=t+1) begin l1[t]=lab_tap[0 +: NB]; p1[t]=pay_tap[0 +: W];
        en=1; @(negedge clk); en=0; @(negedge clk); end
      f=0;
      for (t=0;t<NS;t=t+1) begin
        if (lab_tap[0 +: NB] !== l1[t][NB-1:0]) f=f+1;
        if (pay_tap[0 +: W]  !== p1[t][W-1:0])  f=f+1;
        en=1; @(negedge clk); en=0; @(negedge clk);
      end
      $display("C  engine period 30 under the MAC layer: %0d violations of %0d", f, 2*NS);
      fails = fails + f;
    end

    $display("");
    if (fails==0) $display("RESULT: AI CELL ALL PASS -- exact Z[phi] MAC off the tap, engine period 30 intact");
    else          $display("RESULT: %0d FAILURES", fails);
    $finish;
  end
endmodule
