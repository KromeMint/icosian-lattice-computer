`timescale 1ns/1ps
// PERMUTATION CPU — a programmable group-word machine.
//  State IS the computation: a 7-bit group element (init = identity, node 119).
//  Instructions are group generators applied as pure routing (perm ROMs, 0 DSP):
//    G5/G6  = left-multiply by the icosian generators (together reach all 120)
//    TICK   = the composite C = g5.q.g6 (the silicon-proven tick)
//  Control flow branches on POSITION (JEQ/JMP), no arithmetic counter.
//  Program is LOADABLE (real program RAM) so this is the general machine, not one program.
module perm_cpu #(
    parameter int NB = 7,                        // group-element bits
    parameter int IW = 20,                       // instruction width
    parameter int PA = 8,                        // program address bits
    parameter logic [NB-1:0] START_STATE = 7'd119    // identity
)(
    input  logic           clk,
    input  logic           rst,          // inits state/pc/halted (not the program)
    input  logic           run,          // execute when high and not halted
    input  logic           prog_we,      // program load strobe
    input  logic [PA-1:0]  prog_addr,
    input  logic [IW-1:0]  prog_wdata,
    output logic [NB-1:0]  state,
    output logic [PA-1:0]  pc,
    output logic           halted,
    output logic [7:0]     tick_count
);
    // fixed ISA: generator perm tables (indexed by runtime state -> stay real)
    logic [NB-1:0] rom_g5  [0:119];
    logic [NB-1:0] rom_g6  [0:119];
    logic [NB-1:0] rom_tick[0:119];
    initial begin
        $readmemh("rom_g5.hex",   rom_g5);
        $readmemh("rom_g6.hex",   rom_g6);
        $readmemh("rom_tick.hex", rom_tick);
    end
    // loadable program memory
    logic [IW-1:0] prog [0:(1<<PA)-1];
    always_ff @(posedge clk) if (prog_we) prog[prog_addr] <= prog_wdata;

    logic [IW-1:0] instr;
    logic [3:0]    opcode;
    logic [NB-1:0] imm;
    logic [PA-1:0] target;
    assign instr  = prog[pc];
    assign opcode = instr[18:15];
    assign imm    = instr[14:8];
    assign target = instr[7:0];

    localparam logic [3:0] OP_G5=4'd0, OP_G6=4'd1, OP_TICK=4'd2,
                           OP_JMP=4'd3, OP_JEQ=4'd4, OP_HALT=4'd5;

    always_ff @(posedge clk) begin
        if (rst) begin
            state <= START_STATE; pc <= '0; halted <= 1'b0; tick_count <= 8'd0;
        end else if (run && !halted) begin
            case (opcode)
                OP_G5:   begin state <= rom_g5[state];   pc <= pc + 1'b1; end
                OP_G6:   begin state <= rom_g6[state];   pc <= pc + 1'b1; end
                OP_TICK: begin state <= rom_tick[state]; pc <= pc + 1'b1;
                               tick_count <= tick_count + 8'd1; end
                OP_JMP:  pc <= target;
                OP_JEQ:  pc <= (state == imm) ? target : pc + 1'b1;
                OP_HALT: halted <= 1'b1;
                default: halted <= 1'b1;
            endcase
        end
    end
endmodule
