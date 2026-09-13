`timescale 1ns/1ps
// tick_cpu — the DYNAMICS/coherence CPU. State = the 120-node carrier. A loadable program drives:
//   STEP   : advance the carrier one tick (both a BASE arm and an INJECT arm, kept aligned)
//   LAG k  : set the relative group element C^k for the comparison view
//   INJECT n,v : perturb node n to value v on the inject arm (a tick still happens)
//   READ   : latch diff = popcount( inject_state XOR C^lag(base_state) ) and z = (diff==0)
//   JNZ/JZ t : branch on the last READ's z flag ; HALT
// All group action (LAG = C^k, fold at k=15), nothing linear. Datapath = perm_inject_arm x2 +
// lag_barrel + comparator (all verified separately). 2-phase FETCH/EXEC FSM, like perm_cpu_v2.
module tick_cpu #(parameter int NB=7, parameter int IW=32, parameter int PA=8) (
    input  logic clk, rst, run,
    input  logic prog_we, input logic [PA-1:0] prog_addr, input logic [IW-1:0] prog_wdata,
    output logic [7:0] res_diff,   // last READ diff count
    output logic       z,          // last READ coincidence (diff==0)
    output logic [PA-1:0] pc,
    output logic       halted
);
    // ---- loadable program ----
    logic [IW-1:0] prog [0:(1<<PA)-1];
    always_ff @(posedge clk) if (prog_we) prog[prog_addr] <= prog_wdata;
    logic [IW-1:0] instr; assign instr = prog[pc];
    logic [3:0] op; logic [6:0] a, v; logic [7:0] tgt;
    assign op=instr[31:28]; assign a=instr[27:21]; assign v=instr[20:14]; assign tgt=instr[13:6];
    localparam STEP=4'd0, LAG=4'd1, INJECT=4'd2, READ=4'd3, JNZ=4'd4, JZ=4'd5, HALT=4'd6;

    // ---- datapath: base + inject arms on the carrier ----
    logic loaded; always_ff @(posedge clk) loaded <= rst ? 1'b0 : 1'b1;
    wire load = ~loaded & ~rst;
    logic [120*NB-1:0] seed, base_s, inj_s;
    genvar n; generate for (n=0;n<120;n=n+1) assign seed[n*NB +: NB]=n[NB-1:0]; endgenerate

    logic tick_en, do_inj;
    perm_inject_arm #(.NB(NB)) u_base (.clk,.rst,.load,.enable(tick_en),
        .seed(seed),.inj_en(1'b0),.inj_node(7'd0),.inj_val('0),.state(base_s));
    perm_inject_arm #(.NB(NB)) u_inj (.clk,.rst,.load,.enable(tick_en),
        .seed(seed),.inj_en(do_inj),.inj_node(a),.inj_val(v[NB-1:0]),.state(inj_s));

    // lag view: C^lag(base) ; comparator vs inject
    logic [3:0] lagreg;
    logic [120*NB-1:0] lagged;
    lag_barrel #(.NB(NB),.KMAX(16)) u_lag (.s0(base_s),.k(lagreg),.sk(lagged));
    logic [7:0] dcount;
    always_comb begin
        dcount = 8'd0;
        for (int m=0;m<120;m++) dcount = dcount + {7'd0, (inj_s[m*NB +: NB]!=lagged[m*NB +: NB])};
    end

    // ---- FSM ----
    typedef enum logic {FETCH, EXEC} ph_t; ph_t ph;
    always_ff @(posedge clk) begin
        if (rst) begin pc<='0; halted<=1'b0; z<=1'b0; res_diff<='0; lagreg<=4'd0; ph<=FETCH; end
        else if (run && !halted) begin
            tick_en<=1'b0; do_inj<=1'b0;
            case (ph)
                FETCH: begin
                    ph<=EXEC;
                    if (op==STEP)   tick_en<=1'b1;              // tick during EXEC
                    if (op==INJECT) begin tick_en<=1'b1; do_inj<=1'b1; end
                end
                EXEC: begin
                    ph<=FETCH;
                    case (op)
                        LAG:    begin lagreg<=a[3:0]; pc<=pc+1'b1; end
                        READ:   begin res_diff<=dcount; z<=(dcount==8'd0); pc<=pc+1'b1; end
                        JNZ:    begin pc <= z ? (pc+1'b1) : tgt; end
                        JZ:     begin pc <= z ? tgt : (pc+1'b1); end
                        HALT:   halted<=1'b1;
                        default:pc<=pc+1'b1;                    // STEP, INJECT (tick already issued)
                    endcase
                end
            endcase
        end
    end
endmodule
