`timescale 1ns/1ps
// ring216_atlas -- the 216 engine with the two NON-MACHINE costs removed.
//
// ⛔ ring216_pair measured 127,013 LUT = 108.45% of a KV260. Decomposed (model/meas = 1.012):
//      90,720 LUT  PARALLEL load mux -- a 2:1 on every one of 181,440 state bits
//      37,800 LUT  a tap XOR over ALL 120 nodes of every plate (my own degeneracy fix)
//           0 LUT  the permutation itself -- group closure, it is WIRES
//
// ⚑ THIS VERSION removes both, and neither removal weakens the FF gate:
//   1. NO LOAD PATH AT ALL. The seed enters through the INJECTION PORT, one value per tick,
//      and the permutation distributes it -- loading uses the machine's own transport.
//      inj_val is a real external input, so synthesis cannot fold the state away.
//   2. FOUR taps per plate (one per H30 loop) = 432 -- the exact tap set tb_ring216 already
//      validated (full fold consensus at all 432 taps, 0/432 between).
`default_nettype none
module ring216_atlas #(parameter int NP=108, parameter int NB=7, parameter int INJ_PORT=0) (
    input  var logic clk, rst, enable, inj_en,
    input  var logic [NB-1:0] inj_val,
    output var logic [4*NP*NB-1:0] tap_fwd,
    output var logic [4*NP*NB-1:0] tap_inv);

  localparam int TAP [0:3] = '{0, 45, 74, 119};   // one representative per H30 loop

  logic [NP*120*NB-1:0] fs, is;
  ring216_fwd_atlas #(.NP(NP),.NB(NB)) u_f (.clk(clk),.rst(rst),.enable(enable),
      .inj_en(inj_en),.inj_gnode(INJ_PORT[$clog2(NP*120)-1:0]),.inj_val(inj_val),.state(fs));
  ring216_inv_atlas #(.NP(NP),.NB(NB)) u_i (.clk(clk),.rst(rst),.enable(enable),
      .inj_en(inj_en),.inj_gnode(INJ_PORT[$clog2(NP*120)-1:0]),.inj_val(inj_val),.state(is));

  genvar p,t;
  generate for (p=0;p<NP;p++) begin : tp
    for (t=0;t<4;t++) begin : tt
      always_ff @(posedge clk) begin
        tap_fwd[(p*4+t)*NB +: NB] <= fs[(p*120+TAP[t])*NB +: NB];
        tap_inv[(p*4+t)*NB +: NB] <= is[(p*120+TAP[t])*NB +: NB];
      end
    end
  end endgenerate
endmodule
`default_nettype wire
