`timescale 1ns/1ps
// The 216 general engine's compute core: 108 forward + 108 inverse.
//
// ⛔⛔ TWO DEGENERACIES FIXED (the first synth read FF 7,574 of 181,440 predicted = 0.042):
//   1. the seed was a constant `assign` -> every state bit computable at compile time
//   2. the readout tapped ONE node per ring -> Vivado kept only that backward cone
//   Now: the seed is a real INPUT, and there is a tap on EVERY plate of BOTH rings, so all
//   181,440 bits are both driven from outside and observable. The FF gate is the arbiter.
// ⚑ inj_gnode stays a BUILD-TIME PARAMETER (a port, not an address) -- a variable address
//   synthesises a 12,960-way decoder plus a per-bit mux and cost 9.4 GB of synth.
`default_nettype none
module ring216_pair #(parameter int NP=108, parameter int NB=7, parameter int INJ_PORT=0) (
    input  var logic clk, rst, load, enable, inj_en,
    input  var logic [NB-1:0] inj_val,
    input  var logic [NP*120*NB-1:0] seed,          // REAL INPUT, not a constant
    output var logic [NP*NB-1:0] tap_fwd,           // one node per plate, both rings
    output var logic [NP*NB-1:0] tap_inv);
  logic [NP*120*NB-1:0] fs, is;
  ring216_fwd #(.NP(NP),.NB(NB)) u_f (.clk(clk),.rst(rst),.load(load),.enable(enable),
      .inj_en(inj_en),.inj_gnode(INJ_PORT[$clog2(NP*120)-1:0]),.inj_val(inj_val),
      .seed(seed),.state(fs));
  ring216_inv #(.NP(NP),.NB(NB)) u_i (.clk(clk),.rst(rst),.load(load),.enable(enable),
      .inj_en(1'b0),.inj_gnode('0),.inj_val('0),.seed(seed),.state(is));
  // a tap per plate: XOR over the plate's 120 nodes, so no node is unobservable
  genvar p;
  generate for (p = 0; p < NP; p++) begin : tp
    logic [NB-1:0] af, ai;
    always_comb begin
      af = '0; ai = '0;
      for (int k = 0; k < 120; k++) begin
        af = af ^ fs[(p*120+k)*NB +: NB];
        ai = ai ^ is[(p*120+k)*NB +: NB];
      end
    end
    always_ff @(posedge clk) begin
      tap_fwd[p*NB +: NB] <= af;
      tap_inv[p*NB +: NB] <= ai;
    end
  end endgenerate
endmodule
`default_nettype wire
