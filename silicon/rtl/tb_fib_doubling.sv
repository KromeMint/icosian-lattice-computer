`timescale 1ns/1ps
module tb_fib_doubling;
  logic clk=0; always #5 clk=~clk;
  logic rst,start; logic [31:0] n,m; logic busy,done; logic [31:0] fn;
  fib_doubling_core #(.W(32)) dut(.clk,.rst,.start,.n,.m,.busy,.done,.fn);
  integer fails=0;
  task automatic t(input [31:0] nn, input [31:0] exp);
    @(negedge clk); n=nn; m=32'd1000000007; start=1; @(negedge clk); start=0;
    wait(done); #1;
    $display("F(%0d) mod 1e9+7 = %0d (exp %0d) %s", nn, fn, exp, (fn===exp)?"PASS":"FAIL");
    if(fn!==exp) fails++; @(negedge clk);
  endtask
  initial begin rst=1; start=0; repeat(3) @(negedge clk); rst=0;
    t(32'd1, 32'd1);
    t(32'd2, 32'd1);
    t(32'd10, 32'd55);
    t(32'd20, 32'd6765);
    t(32'd50, 32'd586268941);
    t(32'd90, 32'd210345902);
    t(32'd144, 32'd671547416);
    t(32'd1000, 32'd517691607);
    t(32'd100000, 32'd911435502);
    $display("FIB-DOUBLING %s", (fails==0)?"PASS":"FAIL"); $finish;
  end
endmodule