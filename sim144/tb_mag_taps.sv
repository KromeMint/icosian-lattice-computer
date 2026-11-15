`timescale 1ns/1ps
// tb_mag_taps -- verify the four literal magnitude taps on the carrier, WITH A CONTROL.
//   LEGAL   : nj in 0..119 -> every overlap must land in the 5-value golden alphabet, in_alph=1
//   CONTROL : nj in 120..127 reads past the 120-node image -> in_alph MUST DROP
// If the control does not fire, in_alph is not a detector and the self-cert means nothing.
module tb_mag_taps;
  logic [6:0] nj;
  logic signed [31:0] da[0:3], db[0:3];
  logic [2:0] m[0:3]; logic a[0:3];
  magnitude_tap_const_0   #(.W(32)) t0 (.nj(nj), .dot_a(da[0]), .dot_b(db[0]), .mag(m[0]), .in_alph(a[0]));
  magnitude_tap_const_58  #(.W(32)) t1 (.nj(nj), .dot_a(da[1]), .dot_b(db[1]), .mag(m[1]), .in_alph(a[1]));
  magnitude_tap_const_61  #(.W(32)) t2 (.nj(nj), .dot_a(da[2]), .dot_b(db[2]), .mag(m[2]), .in_alph(a[2]));
  magnitude_tap_const_119 #(.W(32)) t3 (.nj(nj), .dot_a(da[3]), .dot_b(db[3]), .mag(m[3]), .in_alph(a[3]));
  integer k, bad_legal, fired, seen[0:7];
  initial begin
    for (k=0;k<8;k=k+1) seen[k]=0;
    bad_legal = 0;
    for (k=0;k<120;k=k+1) begin
      nj = k[6:0]; #1;
      for (int t=0;t<4;t++) begin
        if (!a[t]) bad_legal = bad_legal + 1;
        seen[m[t]] = seen[m[t]] + 1;
      end
    end
    $display("LEGAL nj = 0..119, four taps = 480 samples");
    $display("  in_alph low on a legal node : %0d   (must be 0)", bad_legal);
    $display("  magnitude code histogram    : 0:%0d 1:%0d 2:%0d 3:%0d 4:%0d  out-of-alphabet(7):%0d",
             seen[0],seen[1],seen[2],seen[3],seen[4],seen[7]);
    fired = 0;
    for (k=120;k<128;k=k+1) begin
      nj = k[6:0]; #1;
      for (int t=0;t<4;t++) if (!a[t]) fired = fired + 1;
    end
    $display("CONTROL nj = 120..127 (past the 120-node image), 32 samples");
    $display("  in_alph DROPPED on          : %0d   (must be > 0)", fired);
    $display("");
    if (bad_legal==0 && seen[7]==0 && fired>0)
      $display("RESULT: PASS -- alphabet closed on legal nodes, CONTROL FIRED");
    else
      $display("RESULT: FAIL -- bad_legal=%0d outOfAlph=%0d controlFired=%0d", bad_legal, seen[7], fired);
    $finish;
  end
endmodule
