`timescale 1ns/1ps
// Does the RTL reversible layer recover its input bit-exactly, and do the controls fail?
module tb_rev_layer;
  localparam int W=16, N=120;
  logic clk=0, rst=1, fwd=1, step=0, load=0;
  logic [N*2*W-1:0] x, y;
  rev_layer #(.W(W)) dut(.clk,.rst,.fwd,.step,.x_in(x),.load,.y_out(y));
  always #5 clk=~clk;
  logic [N*2*W-1:0] seed, after_fwd;
  logic [30:0] lf = 31'h1234_5678;
  int i, D, same, ctrl;

  task automatic run(input int depth, input bit dir);
    // ⛔ settle `fwd` for a FULL cycle before the first step. Assigning fwd and pulsing step in the
    //    same task let the first inverse step latch with fwd still high -> forward D+1 then inverse D,
    //    which showed up as "recovery at D+1" and a DEAD control. Harness race, not a design fault.
    fwd = dir;
    @(posedge clk);
    for (int k=0;k<depth;k++) begin step=1; @(posedge clk); step=0; @(posedge clk); end
  endtask

  initial begin
    $display("========= tb_rev_layer : A REVERSIBLE LAYER IN RTL =========");
    for (i=0;i<N*2;i++) begin
      seed[i*W +: W] = lf[W-1:0];
      lf = {lf[29:0], lf[30]^lf[27]};
    end
    repeat(2) @(posedge clk); rst=0;
    D = 4;

    // forward D layers, then inverse D layers
    x = seed; load=1; @(posedge clk); load=0; @(posedge clk);
    run(D, 1'b1); #1; after_fwd = y;
    run(D, 1'b0); #1;
    same=0; for (i=0;i<N;i++) if (y[i*2*W +: 2*W] === seed[i*2*W +: 2*W]) same++;
    $display("  forward %0d then inverse %0d : %0d/%0d nodes bit-exact", D, D, same, N);

    // CONTROL: one extra inverse step must break it
    x = seed; load=1; @(posedge clk); load=0; @(posedge clk);
    run(D, 1'b1); run(D+1, 1'b0); #1;
    ctrl=0; for (i=0;i<N;i++) if (y[i*2*W +: 2*W] === seed[i*2*W +: 2*W]) ctrl++;
    $display("  CONTROL depth mismatch (D+1) : %0d/%0d  -> %s", ctrl, N, (ctrl<N)?"FIRED":"DEAD");

    // CONTROL: the layer must NOT be the identity after one forward step
    x = seed; load=1; @(posedge clk); load=0; @(posedge clk);
    $display("    [dbg] before step: node0=%08x node1=%08x node119=%08x",
             y[0*2*W +: 2*W], y[1*2*W +: 2*W], y[119*2*W +: 2*W]);
    run(1, 1'b1); #1;
    $display("    [dbg] after  step: node0=%08x node1=%08x node119=%08x",
             y[0*2*W +: 2*W], y[1*2*W +: 2*W], y[119*2*W +: 2*W]);
    $display("    [dbg] seed       : node0=%08x node1=%08x node119=%08x",
             seed[0*2*W +: 2*W], seed[1*2*W +: 2*W], seed[119*2*W +: 2*W]);
    ctrl=0; for (i=0;i<N;i++) if (y[i*2*W +: 2*W] === seed[i*2*W +: 2*W]) ctrl++;
    $display("  CONTROL one fwd == identity? : %0d/%0d  -> %s", ctrl, N, (ctrl<N)?"FIRED (it transforms)":"DEAD");

    $display("  VERDICT: %s", (same==N)?"PASS -- RTL layer is exactly invertible":"FAIL");
    $display("===========================================================");
    $finish;
  end
endmodule
