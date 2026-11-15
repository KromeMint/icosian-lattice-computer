`timescale 1ns/1ps
// `tick_cpu` WITH THE LAG FIXED AT ELABORATION. One variable changed from tick_cpu.sv: the lag view
// comes from `lag_barrel_const #(.K(KFIX))` instead of `lag_barrel` with a runtime `k(lagreg)`.
// EVERYTHING ELSE IS BYTE-FOR-BYTE THE SAME DATAPATH AND FSM.
//
// WHY. tick_cpu measures 4,045 LUT standalone and it INSTANTIATES lag_barrel internally (line 41 of
// tick_cpu.sv) -- so view 5 was never "unattached", it is a component of view 4. Measured 030932Z:
// lag_barrel with a runtime k is 1,680 LUT; with K a parameter it is 0. 1,680 / 840 bits = exactly
// 2.00 LUT/bit = a 16:1 mux. ⇒ 41.5% of tick_cpu's entire LUT budget is the k-select mux.
//
// PREDICTION, STATED BEFORE THE RUN: ~2,365 LUT (-1,680, -41.5%), FF ~1,701 (the 4-bit `lagreg` goes
// too), DSP 0. FALSIFIER: a drop much smaller than 1,680 means `lagreg` fans out somewhere else, or
// the synthesizer was already sharing that mux with other logic.
//
// ⚠ THIS IS A REAL FUNCTIONAL NARROWING, NOT A FREE WIN. A fixed-lag tick_cpu CANNOT EXECUTE `LAG`.
//   The instruction is kept in the decode as an explicit no-op so a program written for tick_cpu
//   still runs, but it silently does nothing -- which is only acceptable when the program uses ONE
//   lag. It is NOT a drop-in replacement, and that is the whole cost of the saving.
//
// ⚠ AND THE "JUST MUX THE VERDICT INSTEAD" IDEA DOES NOT OBVIOUSLY WIN -- SEE `dcount_probe`.
//   Today:        one 840-bit 16:1 mux (1,680) + one comparator (C)
//   Verdict-mux:  N fixed taps (0 LUT each) + N comparators (N*C) + an 8-bit mux (~16)
//   Break-even at N=16:  1,680 + C = 16C + 16  ->  C ~ 111 LUT.
//   A 120x7-bit inequality bank plus a 120-input popcount tree is probably ~350, i.e. 3x over
//   break-even -- but my LUT estimates have been PESSIMISTIC three times in this watch, so C is
//   MEASURED by `dcount_probe`, not reasoned about.
module tick_cpu_fixlag #(parameter int NB=7, parameter int IW=32, parameter int PA=8,
                         parameter int KFIX=15) (
    input  logic clk, rst, run,
    input  logic prog_we, input logic [PA-1:0] prog_addr, input logic [IW-1:0] prog_wdata,
    output logic [7:0] res_diff,
    output logic       z,
    output logic [PA-1:0] pc,
    output logic       halted
);
    logic [IW-1:0] prog [0:(1<<PA)-1];
    always_ff @(posedge clk) if (prog_we) prog[prog_addr] <= prog_wdata;
    logic [IW-1:0] instr; assign instr = prog[pc];
    logic [3:0] op; logic [6:0] a, v; logic [7:0] tgt;
    assign op=instr[31:28]; assign a=instr[27:21]; assign v=instr[20:14]; assign tgt=instr[13:6];
    localparam STEP=4'd0, LAG=4'd1, INJECT=4'd2, READ=4'd3, JNZ=4'd4, JZ=4'd5, HALT=4'd6;

    logic loaded; always_ff @(posedge clk) loaded <= rst ? 1'b0 : 1'b1;
    wire load = ~loaded & ~rst;
    logic [120*NB-1:0] seed, base_s, inj_s;
    genvar n; generate for (n=0;n<120;n=n+1) assign seed[n*NB +: NB]=n[NB-1:0]; endgenerate

    logic tick_en, do_inj;
    perm_inject_arm #(.NB(NB)) u_base (.clk,.rst,.load,.enable(tick_en),
        .seed(seed),.inj_en(1'b0),.inj_node(7'd0),.inj_val('0),.state(base_s));
    perm_inject_arm #(.NB(NB)) u_inj (.clk,.rst,.load,.enable(tick_en),
        .seed(seed),.inj_en(do_inj),.inj_node(a),.inj_val(v[NB-1:0]),.state(inj_s));

    // ---- THE ONLY CHANGE: K at elaboration, so `assign sk = tap[K]` folds to wires. No lagreg. ----
    logic [120*NB-1:0] lagged;
    lag_barrel_const #(.NB(NB),.KMAX(16),.K(KFIX)) u_lag (.s0(base_s),.sk(lagged));

    logic [7:0] dcount;
    always_comb begin
        dcount = 8'd0;
        for (int m=0;m<120;m++) dcount = dcount + {7'd0, (inj_s[m*NB +: NB]!=lagged[m*NB +: NB])};
    end

    typedef enum logic {FETCH, EXEC} ph_t; ph_t ph;
    always_ff @(posedge clk) begin
        if (rst) begin pc<='0; halted<=1'b0; z<=1'b0; res_diff<='0; ph<=FETCH; end
        else if (run && !halted) begin
            tick_en<=1'b0; do_inj<=1'b0;
            case (ph)
                FETCH: begin
                    ph<=EXEC;
                    if (op==STEP)   tick_en<=1'b1;
                    if (op==INJECT) begin tick_en<=1'b1; do_inj<=1'b1; end
                end
                EXEC: begin
                    ph<=FETCH;
                    case (op)
                        LAG:    pc<=pc+1'b1;   // ⚠ EXPLICIT NO-OP: the lag is fixed at elaboration
                        READ:   begin res_diff<=dcount; z<=(dcount==8'd0); pc<=pc+1'b1; end
                        JNZ:    begin pc <= z ? (pc+1'b1) : tgt; end
                        JZ:     begin pc <= z ? tgt : (pc+1'b1); end
                        HALT:   halted<=1'b1;
                        default:pc<=pc+1'b1;
                    endcase
                end
            endcase
        end
    end
endmodule

// Isolates C: the 120x7-bit inequality bank + 120-input popcount that tick_cpu uses to turn two
// 840-bit states into one 8-bit verdict. Both operands are PORTS so nothing can fold away.
// This single number decides whether muxing the VERDICT beats muxing the STATE (break-even ~111 LUT).
module dcount_probe #(parameter int NB=7) (
    input  logic [120*NB-1:0] inj_s,
    input  logic [120*NB-1:0] lagged,
    output logic [7:0]        dcount
);
    always_comb begin
        dcount = 8'd0;
        for (int m=0;m<120;m++) dcount = dcount + {7'd0, (inj_s[m*NB +: NB]!=lagged[m*NB +: NB])};
    end
endmodule
