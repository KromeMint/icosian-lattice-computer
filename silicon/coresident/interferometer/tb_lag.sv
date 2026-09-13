// Verify the LAG primitive: sk = C^k(s0). k=0 -> identical (0 diff); k=15 -> the fold/antipode
// (all 120 differ, no fixed points); intermediate k -> structured. Pure combinational.
`timescale 1ns/1ps
module tb_lag;
  localparam int NB=7;
  logic [120*NB-1:0] s0, sk; logic [3:0] k;
  lag_barrel #(.NB(NB), .KMAX(16)) dut(.s0(s0), .k(k), .sk(sk));
  integer m, d, fails=0, kk;
  initial begin
    for (m=0;m<120;m=m+1) s0[m*NB +: NB]=m[NB-1:0];   // identity labels
    for (kk=0;kk<16;kk=kk+1) begin
      k=kk[3:0];
      #1; d=0;
      for (m=0;m<120;m=m+1) if (s0[m*NB +: NB]!=sk[m*NB +: NB]) d=d+1;
      $display("  lag k=%0d : %0d nodes differ from base", k, d);
      if (kk==0  && d!=0)   begin $display("   FAIL: k=0 should be identity"); fails++; end
      if (kk==15 && d!=120) begin $display("   FAIL: k=15 should be the fold (all 120 differ)"); fails++; end
    end
    if (fails==0) $display("\nRESULT: PASS  (k=0 identity, k=15 fold, dialable C^k)");
    else          $display("\nRESULT: FAIL (%0d)", fails);
    $finish;
  end
endmodule
