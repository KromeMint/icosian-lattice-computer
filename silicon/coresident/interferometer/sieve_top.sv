`timescale 1ns/1ps
// Benchmark #1, M1 -- one-plate wheel-30 residue sieve (RTL), shadowed by sieve_ref.py.
// Each cell is a resident candidate carrying the native tick PHASE phi = n mod 30 (which IS (n mod 2, n mod
// 3, n mod 5) by CRT -- the tick period 30 = the chiral 5x6 clock) plus carried counters c7,c11,c13 = n mod
// {7,11,13} (engineered, persistent). One TICK increments every residue by +1 (the recurrence: advance to
// the next integer, no divisibility recompute). A SIEVE pulse ORs a composite strike into the MARK lane
// (reversible -- the candidate is never erased). Divisibility of p strikes iff (n mod p == 0) and n != p.
module sieve_top #(parameter int NCAND=120) (
    input  logic clk, rst,
    input  logic tick,                        // advance all residues +1 (the recurrence)
    input  logic sieve,                       // OR the composite strike into the mark lane
    input  logic seed_en, input logic [$clog2(NCAND)-1:0] seed_addr,
    input  logic [4:0] seed_phi, input logic [2:0] seed_c7, input logic [3:0] seed_c11, input logic [3:0] seed_c13,
    input  logic [12:0] seed_n,
    input  logic [$clog2(NCAND)-1:0] raddr,
    output logic [4:0] phi_o, output logic mark_o
);
    logic [4:0]  phi  [0:NCAND-1];
    logic [2:0]  c7   [0:NCAND-1];
    logic [3:0]  c11  [0:NCAND-1];
    logic [3:0]  c13  [0:NCAND-1];
    logic [12:0] nval [0:NCAND-1];
    logic        mark [0:NCAND-1];

    genvar g;
    generate for (g=0; g<NCAND; g=g+1) begin : cel
        // native divisibility read from the phase; carried from the counters; guarded by n != p
        wire strike = ((phi[g]%5'd2==0) && nval[g]!=13'd2)
                    | ((phi[g]%5'd3==0) && nval[g]!=13'd3)
                    | ((phi[g]%5'd5==0) && nval[g]!=13'd5)
                    | ((c7 [g]==3'd0)   && nval[g]!=13'd7)
                    | ((c11[g]==4'd0)   && nval[g]!=13'd11)
                    | ((c13[g]==4'd0)   && nval[g]!=13'd13);
        always_ff @(posedge clk) begin
            if (rst) begin phi[g]<=0; c7[g]<=0; c11[g]<=0; c13[g]<=0; nval[g]<=0; mark[g]<=0; end
            else if (seed_en && seed_addr==g[$clog2(NCAND)-1:0]) begin
                phi[g]<=seed_phi; c7[g]<=seed_c7; c11[g]<=seed_c11; c13[g]<=seed_c13; nval[g]<=seed_n; mark[g]<=1'b0;
            end else begin
                if (tick) begin
                    phi[g] <= (phi[g]==5'd29) ? 5'd0 : phi[g]+5'd1;   // native 30-clock (the tick phase)
                    c7 [g] <= (c7 [g]==3'd6)  ? 3'd0 : c7 [g]+3'd1;
                    c11[g] <= (c11[g]==4'd10) ? 4'd0 : c11[g]+4'd1;
                    c13[g] <= (c13[g]==4'd12) ? 4'd0 : c13[g]+4'd1;
                end
                if (sieve) mark[g] <= mark[g] | strike;               // reversible OR into the flag lane
            end
        end
    end endgenerate
    assign phi_o  = phi[raddr];
    assign mark_o = mark[raddr];
endmodule
