`timescale 1ns/1ps
// Second perm_cpu, co-resident as the INVERSE of the first: CPU-A runs a group word W, CPU-B runs
// W^-1, and an on-die comparator self-certifies that they are mutual inverses (inv[r0_A] == r0_B,
// i.e. r0_A . r0_B = E) -- the programmable-word generalization of sigma==C, on one die, no external
// reference. A deliberately-wrong inverse program breaks compose_ok (the negative control).
module perm_inv_pair #(parameter int NB=7, parameter int IW=32, parameter int PA=8) (
    input  logic clk, rst, run,
    input  logic a_we, input logic [PA-1:0] a_addr, input logic [IW-1:0] a_wdata,
    input  logic b_we, input logic [PA-1:0] b_addr, input logic [IW-1:0] b_wdata,
    output logic [NB-1:0] r0_a, r0_b,
    output logic a_halted, b_halted,
    output logic compose_ok,   // 1 when r0_A . r0_B == E (mutual inverses)
    output logic sticky_bad    // latched: both halted but NOT mutual inverses
);
    logic [PA-1:0] pca, pcb; logic eqa, eqb;
    perm_cpu_v2 #(.NB(NB),.IW(IW),.PA(PA)) A (
        .clk(clk),.rst(rst),.run(run),.prog_we(a_we),.prog_addr(a_addr),.prog_wdata(a_wdata),
        .r0_out(r0_a),.pc(pca),.halted(a_halted),.eq(eqa));
    perm_cpu_v2 #(.NB(NB),.IW(IW),.PA(PA)) B (
        .clk(clk),.rst(rst),.run(run),.prog_we(b_we),.prog_addr(b_addr),.prog_wdata(b_wdata),
        .r0_out(r0_b),.pc(pcb),.halted(b_halted),.eq(eqb));

    // on-die composition self-cert: r0_B must equal inv(r0_A)
    logic [NB-1:0] inv_rom [0:119];
    initial $readmemh("inv.hex", inv_rom);
    assign compose_ok = (inv_rom[r0_a] == r0_b);

    always_ff @(posedge clk) begin
        if (rst) sticky_bad <= 1'b0;
        else if (a_halted && b_halted && !compose_ok) sticky_bad <= 1'b1;
    end
endmodule
