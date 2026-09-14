`timescale 1ns/1ps
// Silicon top for the PROGRAMMABLE recurrence sieve. The PS supplies pl_clk0/pl_resetn0; a VIO carries the
// runtime window and results, so ONE bitstream sieves any [2, nmax):
//   VIO out: probe_out0 = nmax[23:0]   probe_out1 = go (level; 1 starts a run, drop to 0 to re-arm)
//   VIO in : probe_in0 = count[23:0]   probe_in1 = chk[23:0]   probe_in2 = done   probe_in3 = ticks[23:0]
// Host loop (Tcl): set nmax, raise go, poll done, read count/chk/ticks, drop go, repeat with a new nmax.
// No ILA / trigger dance -- the VIO both drives and reads, so the sweep is a simple set/poll loop.
module sieve_recur_prog_top;
    wire clk, resetn;
    bd_wrapper u_ps (.pl_clk0(clk), .pl_resetn0(resetn));
    wire rst = ~resetn;

    wire [23:0] nmax;
    wire        go;
    wire [23:0] count, chk, ticks;
    wire        done;

    sieve_recur_prog_core u_core
        (.clk(clk), .rst(rst), .go(go), .nmax(nmax),
         .count(count), .chk(chk), .ticks(ticks), .done(done));

    vio_0 u_vio (
        .clk        (clk),
        .probe_in0  (count),
        .probe_in1  (chk),
        .probe_in2  (done),
        .probe_in3  (ticks),
        .probe_out0 (nmax),
        .probe_out1 (go)
    );
endmodule
