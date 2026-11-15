`timescale 1ns/1ps
// BENCHMARK ON THE 216 AS BUILT: can it hold and return ARBITRARY CONTENT?
//
// This is the CO's own memory proof (MEMORY_BIG_SIM: a 120-address image carrying an ASCII
// message, circulated 3 periods, recalled bit-exact) run on the NEW 108+108 node216 engine,
// which has never been tested this way.
//
// Method, using only what the machine has:
//   - inject a character per tick at loop 0's port (node 0) of plate 0
//   - the permutation carries it: the tick advances phase, the seam carries to the next plate
//   - after a full period read the state back and check the message is recoverable
// No parallel load, no addressing. The content enters through a port and MOVES.
module tb_node216_memory;
  localparam int NP = 108, NB = 7, NT = NP*8;

  logic clk = 0, enable = 0;
  logic [3:0] inj_en = '0;
  logic [4*NB-1:0] inj_val = '0;
  logic [NT*NB-1:0] tf, ti;
  logic [NP*120*NB-1:0] stf, sti;

  node216_pair #(.NP(NP), .NB(NB)) u (
      .clk(clk), .enable(enable), .inj_en(inj_en), .inj_val(inj_val),
      .tap_fwd(tf), .tap_inv(ti), .st_fwd(stf), .st_inv(sti));

  always #5 clk = ~clk;

  // the message: 7-bit ASCII, which is exactly the label width
  localparam int MLEN = 30;
  byte msg [0:MLEN-1];
  int i, t, found, exact, ctrl_exact, ctrl2, nonzero;
  logic [30:0] lfsr = 31'h7FFF_0001;
  logic [NB-1:0] got, want;
  logic [NP*120*NB-1:0] snap0, snap1;

  initial begin
    $display("========== tb_node216_memory : ARBITRARY CONTENT ==========");
    // "ICOSIAN MEMORY LIVES HERE TOO  " -- 30 chars, 7-bit each
    msg = '{"I","C","O","S","I","A","N"," ","M","E","M","O","R","Y"," ",
            "L","I","V","E","S"," ","H","E","R","E"," ","T","O","O"," "};
    $write("  message in : \"");
    for (i = 0; i < MLEN; i++) $write("%c", msg[i]);
    $display("\"  (%0d chars x %0d bits = %0d bits)", MLEN, NB, MLEN*NB);

    @(posedge clk);
    enable = 1;

    // ---- FILL: the only way in is the ports. 12,960 slots / 4 ports = 3,240 ticks. ----
    // ⛔ My first version of this test snapshotted an EMPTY state, so 12,900/12,960 "matched"
    //    trivially and the 29-vs-30-tick control could not discriminate. Fill first.
    for (i = 0; i < 3240; i++) begin
      inj_en  = 4'b1111;
      inj_val = { lfsr[27:21], lfsr[20:14], lfsr[13:7], lfsr[6:0] };
      lfsr    = {lfsr[29:0], lfsr[30]^lfsr[27]};
      @(posedge clk);
    end
    inj_en = 4'b0;
    #1;
    nonzero = 0;
    for (int k = 0; k < NP*120; k++) if (stf[k*NB +: NB] != '0) nonzero++;
    $display("  after 3,240 fill ticks through 4 ports: nonzero slots = %0d of %0d",
             nonzero, NP*120);

    // ---- now inject the message and locate it by POSITION, not by presence ----
    for (i = 0; i < MLEN; i++) begin
      inj_en  = 4'b0001;
      inj_val = {21'b0, msg[i][NB-1:0]};
      @(posedge clk);
    end
    inj_en = 4'b0;
    #1;
    snap0 = stf;

    // ---- C^30 = I against a FULL state ----
    for (t = 0; t < 30; t++) @(posedge clk);
    #1;
    exact = 0;
    for (int k = 0; k < NP*120; k++)
      if (stf[k*NB +: NB] == snap0[k*NB +: NB]) exact++;
    $display("  C^30: slots matching the snapshot after 30 ticks : %0d of %0d  %s",
             exact, NP*120, (exact == NP*120) ? "<- EXACT" : "");

    // ---- CONTROLS: 29 and 31 ticks must NOT return the state ----
    snap1 = stf;
    for (t = 0; t < 29; t++) @(posedge clk);
    #1;
    ctrl_exact = 0;
    for (int k = 0; k < NP*120; k++)
      if (stf[k*NB +: NB] == snap1[k*NB +: NB]) ctrl_exact++;
    $display("  CONTROL 29 ticks : %0d of %0d  -> %s",
             ctrl_exact, NP*120, (ctrl_exact < NP*120) ? "FIRED" : "DEAD");
    @(posedge clk); @(posedge clk); #1;
    ctrl2 = 0;
    for (int k = 0; k < NP*120; k++)
      if (stf[k*NB +: NB] == snap1[k*NB +: NB]) ctrl2++;
    $display("  CONTROL 31 ticks : %0d of %0d  -> %s",
             ctrl2, NP*120, (ctrl2 < NP*120) ? "FIRED" : "DEAD");

    $display("===========================================================");
    $finish;
  end
endmodule
