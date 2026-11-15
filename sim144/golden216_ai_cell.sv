`timescale 1ns/1ps
// golden216_ai_cell.sv -- the engine cell WITH an exact Z[phi] MAC layer on its payload tap.
//
// This is the AI layer. The engine circulates Z[phi] payloads (period 30, SRL-mapped);
// the payload tap is the natural input to a dot product, because every value passes it
// within 30 ticks. Weights are COMPILE-TIME CONSTANTS from the cheap lattice Z + Z*phi,
// so every product is shift-add: 0 DSP.
//
//   engine  : golden216_cell  (labels 4x30x7 + payload 1x30xNW, both in orbit coords)
//   MAC     : NLANE lanes, weight w = CA + CB*phi baked in, y = sum_i x_i * w_i
//   accum   : golden_add semantics -- two integer adds per term, no multiplier
//
// ⛔ 0 DSP expected. The whole point is that a constant weight needs no multiplier.
// ⚠ Combinational MAC tree: fmax of a deep accumulate is NOT MEASURED here.
`default_nettype none
module golden216_ai_cell #(parameter int NB = 7, parameter int W = 8, parameter int NP = 6,
                           parameter int NS = 30, parameter int NORB = 4,
                           parameter int NPAIR = 1, parameter int NW = 2*NPAIR+1,
                           parameter int CID = 0, parameter int NLANE = 16) (
    input  var logic clk, input var logic enable,
    input  var logic lab_we, input var logic [2:0] lab_plate,
    input  var logic [1:0] lab_orbit, input var logic [NB-1:0] lab_data,
    input  var logic inj_we, input var logic [2:0] inj_plate,
    input  var logic [3:0] inj_word, input var logic signed [W-1:0] inj_data,
    output var logic [NP*NORB*NB-1:0] lab_tap,
    output var logic [NP*NW*W-1:0]    pay_tap,
    output var logic signed [W-1:0]   mac_a,
    output var logic signed [W-1:0]   mac_b,
    output var logic                  ovf);

  logic eng_ovf;
  golden216_cell #(.NB(NB), .W(W), .NP(NP), .NS(NS), .NORB(NORB), .NPAIR(NPAIR), .CID(CID)) u_eng (
      .clk(clk), .enable(enable),
      .lab_we(lab_we), .lab_plate(lab_plate), .lab_orbit(lab_orbit), .lab_data(lab_data),
      .inj_we(inj_we), .inj_plate(inj_plate), .inj_word(inj_word), .inj_data(inj_data),
      .lab_tap(lab_tap), .pay_tap(pay_tap), .ovf(eng_ovf));

  // the MAC layer reads the payload tap: NP plates x NPAIR pairs = the available lanes,
  // padded/replicated up to NLANE with distinct constant weights.
  localparam int CAs [0:15] = '{ 1,-1, 2, 0, 1, 3,-2, 1, 0,-3, 2, 1,-1, 4, 0,-2};
  localparam int CBs [0:15] = '{ 1, 2,-1, 1, 3,-1, 2, 0,-2, 1, 1,-3, 4, 0, 2, 1};
  localparam int X = 2*W + 6;
  logic signed [W-1:0] la [0:NLANE-1];
  logic signed [W-1:0] lb [0:NLANE-1];
  logic [NLANE-1:0] lovf;
  genvar i;
  generate for (i = 0; i < NLANE; i++) begin : lane
    // tap word selection: plate (i % NP), pair 0 -> words 0 and 1
    localparam int PL = i % NP;
    wire signed [W-1:0] xa = pay_tap[(PL*NW + 0)*W +: W];
    wire signed [W-1:0] xb = pay_tap[(PL*NW + 1)*W +: W];
    golden_wmul #(.W(W), .CA(CAs[i]), .CB(CBs[i])) u_m (
        .a(xa), .b(xb), .ya(la[i]), .yb(lb[i]), .ovf(lovf[i]));
  end endgenerate
  logic signed [X-1:0] sa, sb;
  always_comb begin
    sa = '0; sb = '0;
    for (int k = 0; k < NLANE; k++) begin sa += X'(la[k]); sb += X'(lb[k]); end
  end
  always_ff @(posedge clk) begin mac_a <= sa[W-1:0]; mac_b <= sb[W-1:0]; end
  always_ff @(posedge clk) ovf <= eng_ovf | (|lovf)
                                 | (sa != X'(signed'(sa[W-1:0]))) | (sb != X'(signed'(sb[W-1:0])));
endmodule
`default_nettype wire
