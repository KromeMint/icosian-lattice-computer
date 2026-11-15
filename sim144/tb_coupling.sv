`timescale 1ns/1ps
module tb_coupling;
  localparam int W=16, N=120;
  logic clk=0, rst=1, fwd=1, step=0, load=0;
  logic [N*2*W-1:0] x, y;
  coupling_layer #(.W(W)) dut(.clk,.rst,.fwd,.step,.load,.x_in(x),.y_out(y));
  always #5 clk=~clk;
  logic [N*2*W-1:0] seed, mid;
  logic [30:0] lf=31'h0ACE_1234;
  int i, D, same, c1, c2, changed;
  task automatic run(input int d, input bit dir);
    fwd=dir; @(posedge clk);
    for (int k=0;k<d;k++) begin step=1; @(posedge clk); step=0; @(posedge clk); end
  endtask
  initial begin
    $display("===== tb_coupling : THE AI LAYER IN RTL (7-layer spec) =====");
    for (i=0;i<N*2;i++) begin seed[i*W +: W]=lf[W-1:0]; lf={lf[29:0],lf[30]^lf[27]}; end
    repeat(2) @(posedge clk); rst=0; @(posedge clk);
    D=7;
    x=seed; load=1; @(posedge clk); load=0; @(posedge clk); #1;
    run(D,1'b1); #1; mid=y;
    changed=0; for (i=0;i<N;i++) if (y[i*2*W +: 2*W] !== seed[i*2*W +: 2*W]) changed++;
    $display("  after %0d forward layers: %0d/%0d nodes CHANGED  (all 120 expected now the tick rotates the partition)", D, changed, N);
    run(D,1'b0); #1;
    same=0; for (i=0;i<N;i++) if (y[i*2*W +: 2*W] === seed[i*2*W +: 2*W]) same++;
    $display("  forward %0d then inverse %0d : %0d/%0d bit-exact", D, D, same, N);
    x=seed; load=1; @(posedge clk); load=0; @(posedge clk);
    run(D,1'b1); run(D-1,1'b0); #1;
    c1=0; for (i=0;i<N;i++) if (y[i*2*W +: 2*W] === seed[i*2*W +: 2*W]) c1++;
    $display("  CONTROL depth D-1 inverse  : %0d/%0d -> %s", c1, N, (c1<N)?"FIRED":"DEAD");
    $display("  VERDICT: %s", (same==N && changed>0 && c1<N) ?
      "PASS -- invertible, non-trivial, control fires" : "FAIL");
    $display("===========================================================");
    $finish;
  end
endmodule
