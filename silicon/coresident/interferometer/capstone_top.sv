`timescale 1ns/1ps
// CAPSTONE co-resident top -- the corpus's named #1: WHERE and WHAT in ONE C, not two stories.
// Each of N carrier nodes holds a GOLDEN DATUM (8 Z[phi] lanes + scale s), and the SINGLE arithmetic tick
// golden_tick (C = g5 q g6, normalized) advances every datum in place. On vertex-valued data the arithmetic
// tick reproduces the permutation (WHERE); on general golden data it is the exact value transform (WHAT) --
// one engine. Write a datum, RUN (circulate), READ: the value FOLDS at t=15 (C^15 = -datum) and RECALLS at
// t=30 (C^30 = +datum), value-exact. This is memory (persistence) and compute (the arithmetic tick) on the
// same carrier, self-certifying by the exact fold/recall.
module capstone_top #(parameter int W=32, parameter int N=8) (
    input  logic clk, rst,
    input  logic [1:0] mode,                 // 0 IDLE, 1 WRITE, 2 RUN, 3 READ
    input  logic we, input logic [$clog2(N)-1:0] waddr,
    input  logic signed [8*W-1:0] wq, input logic signed [W-1:0] ws,
    input  logic [$clog2(N)-1:0] raddr,
    output logic signed [8*W-1:0] rq, output logic signed [W-1:0] rs
);
    localparam int IDLE=0, WRITE=1, RUN=2, READ=3;
    logic signed [8*W-1:0] qd [0:N-1];
    logic signed [W-1:0]   sd [0:N-1];
    genvar g;
    generate for (g=0; g<N; g=g+1) begin : node
        wire signed [8*W-1:0] qn; wire signed [W-1:0] sn; wire ov;
        golden_tick #(.W(W)) u (.q_in(qd[g]), .s_in(sd[g]), .q_out(qn), .s_out(sn), .ovf(ov));
        always_ff @(posedge clk) begin
            if (rst)                               begin qd[g] <= '0; sd[g] <= '0; end
            else if (mode==WRITE) begin
                if (we && waddr==g[$clog2(N)-1:0]) begin qd[g] <= wq; sd[g] <= ws; end
            end
            else if (mode==RUN)                    begin qd[g] <= qn; sd[g] <= sn; end   // the one C: WHERE=WHAT
            // IDLE / READ: hold
        end
    end endgenerate
    assign rq = qd[raddr];
    assign rs = sd[raddr];
endmodule
