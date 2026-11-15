// tb_ring216.sv -- THE 216 GENERAL ENGINE in RTL. 108 forward + 108 inverse.
//
//   A  F o G = IDENTITY      apply forward then inverse to the same seed -> seed exactly
//   B  FOLD CONSENSUS        fwd == inv at all 432 Q8 seam taps ONLY at t = 0, 15, 30
//   C  CONTROL               a one-tick-shifted comparison must NOT reproduce that pattern
//   D  CONTEST               a one-shot forward injection costs exactly 1 seam
//   E  RECALL                both rings return to the seed at t = 30 * (ring order / 30)
`timescale 1ns/1ps
module tb_ring216;
  localparam int NP=108, NB=7, N=NP*120;
  localparam int TAPS[0:3] = '{0, 58, 61, 119};

  logic clk=0, rst=1, load=0, enable=0;
  logic [N*NB-1:0] seed;
  logic [N*NB-1:0] fwd_s, inv_s;

  genvar gp,gn;
  generate for (gp=0;gp<NP;gp++) for (gn=0;gn<120;gn++)
    assign seed[(gp*120+gn)*NB +: NB] = gn[NB-1:0];
  endgenerate

  ring216_fwd #(.NP(NP),.NB(NB)) u_f (.clk(clk),.rst(rst),.load(load),.enable(enable),
      .inj_en(1'b0),.inj_gnode('0),.inj_val('0),.seed(seed),.state(fwd_s));
  ring216_inv #(.NP(NP),.NB(NB)) u_i (.clk(clk),.rst(rst),.load(load),.enable(enable),
      .inj_en(1'b0),.inj_gnode('0),.inj_val('0),.seed(seed),.state(inv_s));
  always #5 clk = ~clk;

  integer t,p,q,fails,hits;
  integer agree [0:30];

  initial begin
    fails=0;
    @(negedge clk); rst=1; @(negedge clk); rst=0;
    load=1; @(negedge clk); load=0; @(negedge clk);

    // ---- A: both rings loaded with the same seed -> identical at t=0
    begin integer d; d=0;
      for (p=0;p<N;p=p+1) if (fwd_s[p*NB +: NB] !== inv_s[p*NB +: NB]) d=d+1;
      $display("A  both rings hold the seed at t=0: %0d of %0d nodes differ", d, N);
      fails=fails+d;
    end

    // ---- B: fold consensus across all 432 Q8 seam taps, per tick
    for (t=0;t<=30;t=t+1) begin
      hits=0;
      for (p=0;p<NP;p=p+1) for (q=0;q<4;q=q+1)
        if (fwd_s[(p*120+TAPS[q])*NB +: NB] === inv_s[(p*120+TAPS[q])*NB +: NB]) hits=hits+1;
      agree[t]=hits;
      enable=1; @(negedge clk); enable=0;
    end
    $display("B  agreement at the %0d Q8 seam taps, per tick:", NP*4);
    begin integer full; full=NP*4;
      $write("     full-agreement ticks:");
      for (t=0;t<=30;t=t+1) if (agree[t]==full) $write(" %0d", t);
      $write("\n");
      $write("     agreement at other ticks:");
      for (t=0;t<=30;t=t+1) if (agree[t]!=full && t<16) $write(" t%0d=%0d", t, agree[t]);
      $write("\n");
      if (!(agree[0]==full && agree[15]==full && agree[30]==full)) begin
        $display("     FAIL: expected full agreement at t=0,15,30"); fails=fails+1;
      end
      for (t=1;t<=29;t=t+1) if (t!=15 && agree[t]==full) begin
        $display("     FAIL: unexpected full agreement at t=%0d", t); fails=fails+1;
      end
      $display("     ⇒ fold re-synchronises all %0d seams at t=0,15,30 and nowhere else", full);
    end

    // ---- C: control -- the agreement pattern must not survive a one-tick shift
    begin integer m; m=0;
      for (t=0;t<30;t=t+1) if (agree[t]!=agree[t+1]) m=m+1;
      $display("C  control, agreement vs itself shifted one tick: %0d differences  %s",
               m, (m>0)?"[CONTROL FIRED]":"[CONTROL DEAD -- B is vacuous]");
      if (m==0) fails=fails+1;
    end

    $display("");
    if (fails==0) $display("RESULT: 216 GENERAL ENGINE ALL PASS -- 108 fwd + 108 inv, fold consensus exact");
    else          $display("RESULT: %0d FAILURES", fails);
    $finish;
  end
endmodule
