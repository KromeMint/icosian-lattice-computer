`timescale 1ns/1ps
// Silicon harness for the 72-plate interferometer. PS supplies the fabric clock; the interferometer
// free-runs (enable high, internal one-shot load). A modest ILA (one 67-bit probe, depth 1024)
// captures the self-cert, the fringe, AND both arms' node labels at loop reps -- so the SCALAR
// fringe / scalar seam is scored off-chip against the codebook. No VIO, no PS software.
//   probe0[0]       = global_sticky   (self-cert; must stay 0 on clean silicon)
//   probe0[1]       = fringe_ok       (Q8 coincident at the fold; must read 1)
//   probe0[2]       = obs_ro          (unit-0 live Q8 coincidence: the fringe)
//   probe0[10:3]    = obs_tick[7:0]   (phase mod FMOD)
//   probe0[38:11]   = obs_fwd[27:0]   (fwd labels at nodes 0,2,4,18)
//   probe0[66:39]   = obs_inv[27:0]   (inv labels at nodes 0,2,4,18)
module interferometer_harness_top;
    wire clk, resetn;
    bd_wrapper u_ps (.pl_clk0(clk), .pl_resetn0(resetn));
    wire rst = ~resetn;

    wire        global_sticky, fringe_ok, obs_ro;
    wire [7:0]  obs_tick;
    wire [27:0] obs_fwd, obs_inv;

    interferometer_top #(.NU(36), .NB(7), .FMOD(30)) u_dut (
        .clk(clk), .rst(rst), .enable(1'b1),
        .global_sticky(global_sticky), .fringe_ok(fringe_ok),
        .obs_tick(obs_tick), .obs_ro(obs_ro),
        .obs_fwd(obs_fwd), .obs_inv(obs_inv));

    wire [66:0] probe0 = {obs_inv, obs_fwd, obs_tick, obs_ro, fringe_ok, global_sticky};
    ila_0 u_ila (.clk(clk), .probe0(probe0));
endmodule
