`timescale 1ns/1ps
module tb_scan;
  localparam int NB=7;
  logic clk=0, rst, load, enable, check=0;
  logic [120*NB-1:0] fwd_seed, inv_seed;
  logic ro_match, all_match, sticky_err;
  always #5 clk=~clk;
  interferometer_unit #(.NB(NB)) dut(.clk,.rst,.load,.enable,.check,.fwd_seed,.inv_seed,.ro_match,.all_match,.sticky_err);
  integer n,t;
  initial begin
    for (n=0;n<120;n=n+1) begin fwd_seed[n*NB +: NB]=n[NB-1:0]; inv_seed[n*NB +: NB]=n[NB-1:0]; end
    rst=1; load=0; enable=0; @(posedge clk); @(posedge clk);
    rst=0; load=1; @(posedge clk);
    load=0; enable=1;
    for (t=1;t<=30;t=t+1) begin
      @(posedge clk); #1;
      $display("t=%0d  all_match=%0d ro_match=%0d  fwd[0]=%0d inv[0]=%0d  fwd[1]=%0d inv[1]=%0d",
               t, all_match, ro_match,
               dut.fs[0 +: NB], dut.is_[0 +: NB], dut.fs[1*NB +: NB], dut.is_[1*NB +: NB]);
    end
    $finish;
  end
endmodule
