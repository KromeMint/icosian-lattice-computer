`timescale 1ns/1ps
// PERM-ISA v2 — group-element register machine (exact, 0 DSP).
//  8 registers hold group elements (7-bit node indices). Core op = group MUL via
//  the Cayley table (BRAM). Two-cycle FETCH/EXEC so the synchronous Cayley read lands.
//  Instr[31:28]=op  [27:25]=rd  [24:22]=rs  [21:15]=imm7  [14:7]=target8
module perm_cpu_v2 #(
    parameter int NB = 7,
    parameter int IW = 32,
    parameter int PA = 8,
    parameter logic [NB-1:0] E = 7'd119,     // identity node
    parameter logic [NB-1:0] NEG = 7'd0      // -1 node (fold target)
)(
    input  logic          clk, rst, run,
    input  logic          prog_we,
    input  logic [PA-1:0] prog_addr,
    input  logic [IW-1:0] prog_wdata,
    output logic [NB-1:0] r0_out,            // R[0], the result register
    output logic [PA-1:0] pc,
    output logic          halted,
    output logic          eq
);
    // ---- fixed ISA tables ----
    (* rom_style="block" *) logic [NB-1:0] cayley [0:16383];   // a*120+b -> a.b
    logic [NB-1:0] rom_inv [0:119];
    logic [NB-1:0] rom_tick[0:119];
    initial begin
        $readmemh("cayley.hex",   cayley);
        $readmemh("inv.hex",      rom_inv);
        $readmemh("rom_tick.hex", rom_tick);
    end
    // ---- loadable program ----
    logic [IW-1:0] prog [0:(1<<PA)-1];
    always_ff @(posedge clk) if (prog_we) prog[prog_addr] <= prog_wdata;

    // ---- register file ----
    logic [NB-1:0] R [0:7];
    assign r0_out = R[0];

    // ---- decode ----
    logic [IW-1:0] instr; assign instr = prog[pc];
    logic [3:0]    op;  logic [2:0] rd, rs; logic [6:0] imm; logic [7:0] tgt;
    assign op=instr[31:28]; assign rd=instr[27:25]; assign rs=instr[24:22];
    assign imm=instr[21:15]; assign tgt=instr[14:7];
    localparam SETI=4'd0,MOV=4'd1,MUL=4'd2,INV=4'd3,FOLD=4'd4,TICK=4'd5,
               CMP=4'd6,JMP=4'd7,JEQ=4'd8,JNE=4'd9,HALT=4'd10;

    // ---- Cayley synchronous read: address set in FETCH, data valid in EXEC ----
    logic [13:0]   cay_addr;
    logic [NB-1:0] cay_dout;
    always_comb begin
        // MUL: rd.rs ; FOLD: rd.NEG
        cay_addr = (op==FOLD) ? (R[rd]*14'd120 + NEG) : (R[rd]*14'd120 + R[rs]);
    end
    always_ff @(posedge clk) cay_dout <= cayley[cay_addr];

    // ---- 2-cycle FSM ----
    typedef enum logic {FETCH, EXEC} ph_t;  ph_t ph;
    integer i;
    always_ff @(posedge clk) begin
        if (rst) begin
            for (i=0;i<8;i=i+1) R[i] <= E;
            pc<='0; halted<=1'b0; eq<=1'b0; ph<=FETCH;
        end else if (run && !halted) begin
            case (ph)
                FETCH: ph <= EXEC;                         // let cay_dout / reads settle
                EXEC: begin
                    ph <= FETCH;
                    case (op)
                        SETI: begin R[rd]<=imm;            pc<=pc+1'b1; end
                        MOV:  begin R[rd]<=R[rs];          pc<=pc+1'b1; end
                        MUL:  begin R[rd]<=cay_dout;       pc<=pc+1'b1; end
                        FOLD: begin R[rd]<=cay_dout;       pc<=pc+1'b1; end
                        INV:  begin R[rd]<=rom_inv[R[rd]]; pc<=pc+1'b1; end
                        TICK: begin R[rd]<=rom_tick[R[rd]];pc<=pc+1'b1; end
                        CMP:  begin eq<=(R[rd]==R[rs]);    pc<=pc+1'b1; end
                        JMP:  pc<=tgt;
                        JEQ:  pc<=(eq ? tgt : pc+1'b1);
                        JNE:  pc<=(eq ? pc+1'b1 : tgt);
                        HALT: halted<=1'b1;
                        default: halted<=1'b1;
                    endcase
                end
            endcase
        end
    end
endmodule
