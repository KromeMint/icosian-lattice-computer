`timescale 1ns/1ps
// The co-resident complex: FOUR CPUs on one die, four views of the same carrier.
//   perm_inv_pair : perm_cpu (forward group-word) + 2nd perm_cpu (inverse) + composition self-cert
//   tick_cpu      : dynamics (tick + lag + inject + compare)
//   golden_reg_cpu: value / exact Q(sqrt5) arithmetic
// Read out through ONE NARROW 32-bit status word (verdicts + a few result bits, NOT full states) --
// the discipline that avoids the wide-ILA congestion that sank the earlier 4-engine build.
module coresident_complex #(parameter int NB=7, parameter int IW=32, parameter int PA=8, parameter int W=32) (
    input  logic clk, rst, run,
    input  logic pa_we, input logic [PA-1:0] pa_addr, input logic [IW-1:0] pa_wdata,   // perm fwd
    input  logic pb_we, input logic [PA-1:0] pb_addr, input logic [IW-1:0] pb_wdata,   // perm inv
    input  logic tk_we, input logic [PA-1:0] tk_addr, input logic [IW-1:0] tk_wdata,   // tick
    input  logic rg_we, input logic [PA-1:0] rg_addr, input logic [IW-1:0] rg_wdata,   // reg
    input  logic [4:0] rg_out_sel,
    output logic [31:0] status
);
    logic [NB-1:0] r0_a, r0_b; logic pa_h, pb_h, compose_ok, perm_sticky;
    perm_inv_pair #(.NB(NB),.IW(IW),.PA(PA)) PP (
        .clk,.rst,.run,
        .a_we(pa_we),.a_addr(pa_addr),.a_wdata(pa_wdata),
        .b_we(pb_we),.b_addr(pb_addr),.b_wdata(pb_wdata),
        .r0_a(r0_a),.r0_b(r0_b),.a_halted(pa_h),.b_halted(pb_h),
        .compose_ok(compose_ok),.sticky_bad(perm_sticky));

    logic [7:0] tk_diff; logic tk_z, tk_h; logic [PA-1:0] tk_pc;
    tick_cpu #(.NB(NB),.IW(IW),.PA(PA)) TC (
        .clk,.rst,.run,.prog_we(tk_we),.prog_addr(tk_addr),.prog_wdata(tk_wdata),
        .res_diff(tk_diff),.z(tk_z),.pc(tk_pc),.halted(tk_h));

    logic rg_h, rg_z, rg_sn; logic signed [W-1:0] rg_a, rg_b; logic [PA-1:0] rg_pc;
    golden_reg_cpu #(.W(W),.IW(IW),.PA(PA)) RC (
        .clk,.rst,.run,.prog_we(rg_we),.prog_addr(rg_addr),.prog_wdata(rg_wdata),
        .pc(rg_pc),.halted(rg_h),.zflag(rg_z),.sflag_neg(rg_sn),
        .r_out_a(rg_a),.r_out_b(rg_b),.out_sel(rg_out_sel));

    // NARROW combined status: verdicts + a few result bits (32 bits total)
    assign status = { rg_a[8:0],            // [31:23] reg result low 9 bits (factorial 120 fits)
                      tk_diff,              // [22:15] tick comparator diff
                      r0_a,                 // [14:8]  perm-A result register
                      rg_h, rg_z,           // [7:6]
                      tk_h, tk_z,           // [5:4]
                      pa_h, pb_h,           // [3:2]
                      perm_sticky, compose_ok }; // [1:0]
endmodule
