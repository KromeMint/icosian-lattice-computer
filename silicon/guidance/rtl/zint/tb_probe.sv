`timescale 1ns/1ps
module tb_probe;
  localparam int WQ=10, WS=24;
  `include "znbody_vectors.vh"
  logic signed [WQ-1:0] q1a[0:3],q1b[0:3],q2a[0:3],q2b[0:3];
  logic signed [WS-1:0] s1,s2;
  logic signed [24:0] ga[0:3], gb[0:3];
  logic signed [74:0] d2a, d2b;
  znbody #(.WQ(WQ),.WS(WS)) dut (.q1a(q1a),.q1b(q1b),.q2a(q2a),.q2b(q2b),
                                 .s1(s1),.s2(s2),.ga(ga),.gb(gb),.d2a(d2a),.d2b(d2b));
  initial begin
    for (int m=0;m<4;m++) begin
      q1a[m]=Q1A[82][m]; q1b[m]=Q1B[82][m]; q2a[m]=Q2A[82][m]; q2b[m]=Q2B[82][m];
    end
    s1=S1[82]; s2=S2[82]; #1;
    $display("PROBE s1=%0d s2=%0d", s1, s2);
    for (int m=0;m<4;m++)
      $display("PROBE c1a[%0d]=%0d c1b[%0d]=%0d q2a=%0d q2b=%0d", m,dut.c1a[m],m,dut.c1b[m],q2a[m],q2b[m]);
    $display("PROBE ga0=%0d exp=%0d", ga[0], GA[82][0]);
    
    
    $finish;
  end
endmodule
