`timescale 1ns/1ps
// Clocked arithmetic-tick iterator: one golden_tick per clock. load seeds (q0,s0); each subsequent clock
// applies C(q)=g5 q g6 (normalized). After N clocks past load, (q,s) = C^N(q0). Registers break the
// combinational depth so the settle converges.
module tick_iter #(parameter int W=32) (
    input  logic clk, input logic load,
    input  logic signed [8*W-1:0] q_in, input logic signed [W-1:0] s_in,
    output logic signed [8*W-1:0] q, output logic signed [W-1:0] s
);
    wire signed [8*W-1:0] qn; wire signed [W-1:0] sn; wire ov;
    golden_tick #(.W(W)) u (.q_in(q), .s_in(s), .q_out(qn), .s_out(sn), .ovf(ov));
    always_ff @(posedge clk) begin
        if (load) begin q <= q_in; s <= s_in; end
        else      begin q <= qn;   s <= sn;   end
    end
endmodule
