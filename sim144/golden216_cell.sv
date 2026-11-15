// ============================================================================
// golden216_cell.sv -- THE CORRECT 216 CELL. Both layers in ORBIT COORDINATES.
//
// ⚑⚑ THE REALISATION: the LABEL layer circulates too. The in-plate node map is four
//    30-orbits, so in ORBIT coordinates it is a SHIFT REGISTER -- exactly like the
//    payload. Expressed that way, Vivado maps the resident slots into SRL16E/SRLC32E
//    and the state leaves the flip-flops. The label 216 cost 186,499 FF (79.6%) only
//    because I wrote it in NODE coordinates as 120 independent registers.
//    ⇒ "static permutative layer" is not a metaphor. It IS a shift register.
//
// ⚑ MEASURED orbit structure: crossings fall in only TWO of the four orbits.
//   orbit 0: crossings at 6 slot positions   orbit 1: NONE (resident)
//   orbit 2: NONE (resident)                 orbit 3: crossings at 6 slot positions
//   A crossing advances the PLATE by one; resident slots are a pure shift.
//
// LAYERS
//   labels : 4 orbits x 30 slots x NB bits    -- the 600-cell vertex index (addressing)
//   payload: 1 orbit  x 30 slots x NW words   -- NPAIR Z[phi] pairs + 1 scale word
// Payload seam = (a, a-b): ONE SUBTRACT per pair, an involution. ovf = a-b width check.
// ⛔ No multiplier, no DSP, no BRAM. Injection is ONE port; extraction is ONE tap.
// ============================================================================
`default_nettype none

module golden216_cell #(parameter int NB = 7, parameter int W = 8, parameter int NP = 6,
                        parameter int NS = 30, parameter int NORB = 4,
                        parameter int NPAIR = 1, parameter int NW = 2*NPAIR+1,
                        parameter int CID = 0) (
    input  var logic clk,
    input  var logic enable,
    // label injection: one port
    input  var logic                 lab_we,
    input  var logic [2:0]           lab_plate,
    input  var logic [1:0]           lab_orbit,
    input  var logic [NB-1:0]        lab_data,
    // payload injection: one port
    input  var logic                 inj_we,
    input  var logic [2:0]           inj_plate,
    input  var logic [3:0]           inj_word,
    input  var logic signed [W-1:0]  inj_data,
    // fixed taps
    output var logic [NP*NORB*NB-1:0] lab_tap,
    output var logic [NP*NW*W-1:0]    pay_tap,
    output var logic                  ovf);

  logic [NB-1:0]       lab [0:NP-1][0:NORB-1][0:NS-1];
  logic signed [W-1:0] pay [0:NP-1][0:NS-1][0:NW-1];
  genvar gp, go, gs, gw;
  // ---- LABEL layer: pure shift per orbit; crossing slots advance the plate ----
  generate for (gp = 0; gp < NP; gp++) begin : lp
    always_ff @(posedge clk) if (enable) lab[((gp+1)%NP)][0][1] <= lab[gp][0][0];
    always_ff @(posedge clk) if (enable) lab[gp][0][2] <= lab[gp][0][1];
    always_ff @(posedge clk) if (enable) lab[gp][0][3] <= lab[gp][0][2];
    always_ff @(posedge clk) if (enable) lab[gp][0][4] <= lab[gp][0][3];
    always_ff @(posedge clk) if (enable) lab[gp][0][5] <= lab[gp][0][4];
    always_ff @(posedge clk) if (enable) lab[((gp+1)%NP)][0][6] <= lab[gp][0][5];
    always_ff @(posedge clk) if (enable) lab[gp][0][7] <= lab[gp][0][6];
    always_ff @(posedge clk) if (enable) lab[gp][0][8] <= lab[gp][0][7];
    always_ff @(posedge clk) if (enable) lab[gp][0][9] <= lab[gp][0][8];
    always_ff @(posedge clk) if (enable) lab[gp][0][10] <= lab[gp][0][9];
    always_ff @(posedge clk) if (enable) lab[((gp+1)%NP)][0][11] <= lab[gp][0][10];
    always_ff @(posedge clk) if (enable) lab[gp][0][12] <= lab[gp][0][11];
    always_ff @(posedge clk) if (enable) lab[gp][0][13] <= lab[gp][0][12];
    always_ff @(posedge clk) if (enable) lab[gp][0][14] <= lab[gp][0][13];
    always_ff @(posedge clk) if (enable) lab[gp][0][15] <= lab[gp][0][14];
    always_ff @(posedge clk) if (enable) lab[((gp+1)%NP)][0][16] <= lab[gp][0][15];
    always_ff @(posedge clk) if (enable) lab[gp][0][17] <= lab[gp][0][16];
    always_ff @(posedge clk) if (enable) lab[gp][0][18] <= lab[gp][0][17];
    always_ff @(posedge clk) if (enable) lab[gp][0][19] <= lab[gp][0][18];
    always_ff @(posedge clk) if (enable) lab[gp][0][20] <= lab[gp][0][19];
    always_ff @(posedge clk) if (enable) lab[((gp+1)%NP)][0][21] <= lab[gp][0][20];
    always_ff @(posedge clk) if (enable) lab[gp][0][22] <= lab[gp][0][21];
    always_ff @(posedge clk) if (enable) lab[gp][0][23] <= lab[gp][0][22];
    always_ff @(posedge clk) if (enable) lab[gp][0][24] <= lab[gp][0][23];
    always_ff @(posedge clk) if (enable) lab[gp][0][25] <= lab[gp][0][24];
    always_ff @(posedge clk) if (enable) lab[((gp+1)%NP)][0][26] <= lab[gp][0][25];
    always_ff @(posedge clk) if (enable) lab[gp][0][27] <= lab[gp][0][26];
    always_ff @(posedge clk) if (enable) lab[gp][0][28] <= lab[gp][0][27];
    always_ff @(posedge clk) if (enable) lab[gp][0][29] <= lab[gp][0][28];
    always_ff @(posedge clk) begin
      if (lab_we && lab_plate == gp[2:0] && lab_orbit == 2'd0)
        lab[gp][0][0] <= lab_data;
      else if (enable) lab[gp][0][0] <= lab[gp][0][29];
    end
    always_ff @(posedge clk) if (enable) lab[gp][1][1] <= lab[gp][1][0];
    always_ff @(posedge clk) if (enable) lab[gp][1][2] <= lab[gp][1][1];
    always_ff @(posedge clk) if (enable) lab[gp][1][3] <= lab[gp][1][2];
    always_ff @(posedge clk) if (enable) lab[gp][1][4] <= lab[gp][1][3];
    always_ff @(posedge clk) if (enable) lab[gp][1][5] <= lab[gp][1][4];
    always_ff @(posedge clk) if (enable) lab[gp][1][6] <= lab[gp][1][5];
    always_ff @(posedge clk) if (enable) lab[gp][1][7] <= lab[gp][1][6];
    always_ff @(posedge clk) if (enable) lab[gp][1][8] <= lab[gp][1][7];
    always_ff @(posedge clk) if (enable) lab[gp][1][9] <= lab[gp][1][8];
    always_ff @(posedge clk) if (enable) lab[gp][1][10] <= lab[gp][1][9];
    always_ff @(posedge clk) if (enable) lab[gp][1][11] <= lab[gp][1][10];
    always_ff @(posedge clk) if (enable) lab[gp][1][12] <= lab[gp][1][11];
    always_ff @(posedge clk) if (enable) lab[gp][1][13] <= lab[gp][1][12];
    always_ff @(posedge clk) if (enable) lab[gp][1][14] <= lab[gp][1][13];
    always_ff @(posedge clk) if (enable) lab[gp][1][15] <= lab[gp][1][14];
    always_ff @(posedge clk) if (enable) lab[gp][1][16] <= lab[gp][1][15];
    always_ff @(posedge clk) if (enable) lab[gp][1][17] <= lab[gp][1][16];
    always_ff @(posedge clk) if (enable) lab[gp][1][18] <= lab[gp][1][17];
    always_ff @(posedge clk) if (enable) lab[gp][1][19] <= lab[gp][1][18];
    always_ff @(posedge clk) if (enable) lab[gp][1][20] <= lab[gp][1][19];
    always_ff @(posedge clk) if (enable) lab[gp][1][21] <= lab[gp][1][20];
    always_ff @(posedge clk) if (enable) lab[gp][1][22] <= lab[gp][1][21];
    always_ff @(posedge clk) if (enable) lab[gp][1][23] <= lab[gp][1][22];
    always_ff @(posedge clk) if (enable) lab[gp][1][24] <= lab[gp][1][23];
    always_ff @(posedge clk) if (enable) lab[gp][1][25] <= lab[gp][1][24];
    always_ff @(posedge clk) if (enable) lab[gp][1][26] <= lab[gp][1][25];
    always_ff @(posedge clk) if (enable) lab[gp][1][27] <= lab[gp][1][26];
    always_ff @(posedge clk) if (enable) lab[gp][1][28] <= lab[gp][1][27];
    always_ff @(posedge clk) if (enable) lab[gp][1][29] <= lab[gp][1][28];
    always_ff @(posedge clk) begin
      if (lab_we && lab_plate == gp[2:0] && lab_orbit == 2'd1)
        lab[gp][1][0] <= lab_data;
      else if (enable) lab[gp][1][0] <= lab[gp][1][29];
    end
    always_ff @(posedge clk) if (enable) lab[gp][2][1] <= lab[gp][2][0];
    always_ff @(posedge clk) if (enable) lab[gp][2][2] <= lab[gp][2][1];
    always_ff @(posedge clk) if (enable) lab[gp][2][3] <= lab[gp][2][2];
    always_ff @(posedge clk) if (enable) lab[gp][2][4] <= lab[gp][2][3];
    always_ff @(posedge clk) if (enable) lab[gp][2][5] <= lab[gp][2][4];
    always_ff @(posedge clk) if (enable) lab[gp][2][6] <= lab[gp][2][5];
    always_ff @(posedge clk) if (enable) lab[gp][2][7] <= lab[gp][2][6];
    always_ff @(posedge clk) if (enable) lab[gp][2][8] <= lab[gp][2][7];
    always_ff @(posedge clk) if (enable) lab[gp][2][9] <= lab[gp][2][8];
    always_ff @(posedge clk) if (enable) lab[gp][2][10] <= lab[gp][2][9];
    always_ff @(posedge clk) if (enable) lab[gp][2][11] <= lab[gp][2][10];
    always_ff @(posedge clk) if (enable) lab[gp][2][12] <= lab[gp][2][11];
    always_ff @(posedge clk) if (enable) lab[gp][2][13] <= lab[gp][2][12];
    always_ff @(posedge clk) if (enable) lab[gp][2][14] <= lab[gp][2][13];
    always_ff @(posedge clk) if (enable) lab[gp][2][15] <= lab[gp][2][14];
    always_ff @(posedge clk) if (enable) lab[gp][2][16] <= lab[gp][2][15];
    always_ff @(posedge clk) if (enable) lab[gp][2][17] <= lab[gp][2][16];
    always_ff @(posedge clk) if (enable) lab[gp][2][18] <= lab[gp][2][17];
    always_ff @(posedge clk) if (enable) lab[gp][2][19] <= lab[gp][2][18];
    always_ff @(posedge clk) if (enable) lab[gp][2][20] <= lab[gp][2][19];
    always_ff @(posedge clk) if (enable) lab[gp][2][21] <= lab[gp][2][20];
    always_ff @(posedge clk) if (enable) lab[gp][2][22] <= lab[gp][2][21];
    always_ff @(posedge clk) if (enable) lab[gp][2][23] <= lab[gp][2][22];
    always_ff @(posedge clk) if (enable) lab[gp][2][24] <= lab[gp][2][23];
    always_ff @(posedge clk) if (enable) lab[gp][2][25] <= lab[gp][2][24];
    always_ff @(posedge clk) if (enable) lab[gp][2][26] <= lab[gp][2][25];
    always_ff @(posedge clk) if (enable) lab[gp][2][27] <= lab[gp][2][26];
    always_ff @(posedge clk) if (enable) lab[gp][2][28] <= lab[gp][2][27];
    always_ff @(posedge clk) if (enable) lab[gp][2][29] <= lab[gp][2][28];
    always_ff @(posedge clk) begin
      if (lab_we && lab_plate == gp[2:0] && lab_orbit == 2'd2)
        lab[gp][2][0] <= lab_data;
      else if (enable) lab[gp][2][0] <= lab[gp][2][29];
    end
    always_ff @(posedge clk) if (enable) lab[gp][3][1] <= lab[gp][3][0];
    always_ff @(posedge clk) if (enable) lab[gp][3][2] <= lab[gp][3][1];
    always_ff @(posedge clk) if (enable) lab[((gp+1)%NP)][3][3] <= lab[gp][3][2];
    always_ff @(posedge clk) if (enable) lab[gp][3][4] <= lab[gp][3][3];
    always_ff @(posedge clk) if (enable) lab[gp][3][5] <= lab[gp][3][4];
    always_ff @(posedge clk) if (enable) lab[gp][3][6] <= lab[gp][3][5];
    always_ff @(posedge clk) if (enable) lab[gp][3][7] <= lab[gp][3][6];
    always_ff @(posedge clk) if (enable) lab[((gp+1)%NP)][3][8] <= lab[gp][3][7];
    always_ff @(posedge clk) if (enable) lab[gp][3][9] <= lab[gp][3][8];
    always_ff @(posedge clk) if (enable) lab[gp][3][10] <= lab[gp][3][9];
    always_ff @(posedge clk) if (enable) lab[gp][3][11] <= lab[gp][3][10];
    always_ff @(posedge clk) if (enable) lab[gp][3][12] <= lab[gp][3][11];
    always_ff @(posedge clk) if (enable) lab[((gp+1)%NP)][3][13] <= lab[gp][3][12];
    always_ff @(posedge clk) if (enable) lab[gp][3][14] <= lab[gp][3][13];
    always_ff @(posedge clk) if (enable) lab[gp][3][15] <= lab[gp][3][14];
    always_ff @(posedge clk) if (enable) lab[gp][3][16] <= lab[gp][3][15];
    always_ff @(posedge clk) if (enable) lab[gp][3][17] <= lab[gp][3][16];
    always_ff @(posedge clk) if (enable) lab[((gp+1)%NP)][3][18] <= lab[gp][3][17];
    always_ff @(posedge clk) if (enable) lab[gp][3][19] <= lab[gp][3][18];
    always_ff @(posedge clk) if (enable) lab[gp][3][20] <= lab[gp][3][19];
    always_ff @(posedge clk) if (enable) lab[gp][3][21] <= lab[gp][3][20];
    always_ff @(posedge clk) if (enable) lab[gp][3][22] <= lab[gp][3][21];
    always_ff @(posedge clk) if (enable) lab[((gp+1)%NP)][3][23] <= lab[gp][3][22];
    always_ff @(posedge clk) if (enable) lab[gp][3][24] <= lab[gp][3][23];
    always_ff @(posedge clk) if (enable) lab[gp][3][25] <= lab[gp][3][24];
    always_ff @(posedge clk) if (enable) lab[gp][3][26] <= lab[gp][3][25];
    always_ff @(posedge clk) if (enable) lab[gp][3][27] <= lab[gp][3][26];
    always_ff @(posedge clk) if (enable) lab[((gp+1)%NP)][3][28] <= lab[gp][3][27];
    always_ff @(posedge clk) if (enable) lab[gp][3][29] <= lab[gp][3][28];
    always_ff @(posedge clk) begin
      if (lab_we && lab_plate == gp[2:0] && lab_orbit == 2'd3)
        lab[gp][3][0] <= lab_data;
      else if (enable) lab[gp][3][0] <= lab[gp][3][29];
    end
  end endgenerate

  // ---- PAYLOAD on orbit 0; seam at slot positions [0, 5, 10, 15, 20, 25] ----
  logic signed [NW*W-1:0] pin [0:NP-1][0:NS-1];
  logic signed [NW*W-1:0] pout [0:NP-1][0:NS-1];
  logic [NP*NS-1:0] sovf;
  generate for (gp = 0; gp < NP; gp++) begin : pk
    for (gs = 0; gs < NS; gs++) begin : ks
      for (gw = 0; gw < NW; gw++) begin : kw
        assign pin[gp][gs][gw*W +: W] = pay[gp][gs][gw];
      end
    end
  end endgenerate

  generate for (gp = 0; gp < NP; gp++) begin : sm
    golden_seam_n #(.W(W), .NPAIR(NPAIR)) u_s0 (.node_in(pin[gp][0]),
                      .node_across(pout[gp][0]), .ovf(sovf[gp*NS+0]));
    assign pout[gp][1] = pin[gp][1];  assign sovf[gp*NS+1] = 1'b0;
    assign pout[gp][2] = pin[gp][2];  assign sovf[gp*NS+2] = 1'b0;
    assign pout[gp][3] = pin[gp][3];  assign sovf[gp*NS+3] = 1'b0;
    assign pout[gp][4] = pin[gp][4];  assign sovf[gp*NS+4] = 1'b0;
    golden_seam_n #(.W(W), .NPAIR(NPAIR)) u_s5 (.node_in(pin[gp][5]),
                      .node_across(pout[gp][5]), .ovf(sovf[gp*NS+5]));
    assign pout[gp][6] = pin[gp][6];  assign sovf[gp*NS+6] = 1'b0;
    assign pout[gp][7] = pin[gp][7];  assign sovf[gp*NS+7] = 1'b0;
    assign pout[gp][8] = pin[gp][8];  assign sovf[gp*NS+8] = 1'b0;
    assign pout[gp][9] = pin[gp][9];  assign sovf[gp*NS+9] = 1'b0;
    golden_seam_n #(.W(W), .NPAIR(NPAIR)) u_s10 (.node_in(pin[gp][10]),
                      .node_across(pout[gp][10]), .ovf(sovf[gp*NS+10]));
    assign pout[gp][11] = pin[gp][11];  assign sovf[gp*NS+11] = 1'b0;
    assign pout[gp][12] = pin[gp][12];  assign sovf[gp*NS+12] = 1'b0;
    assign pout[gp][13] = pin[gp][13];  assign sovf[gp*NS+13] = 1'b0;
    assign pout[gp][14] = pin[gp][14];  assign sovf[gp*NS+14] = 1'b0;
    golden_seam_n #(.W(W), .NPAIR(NPAIR)) u_s15 (.node_in(pin[gp][15]),
                      .node_across(pout[gp][15]), .ovf(sovf[gp*NS+15]));
    assign pout[gp][16] = pin[gp][16];  assign sovf[gp*NS+16] = 1'b0;
    assign pout[gp][17] = pin[gp][17];  assign sovf[gp*NS+17] = 1'b0;
    assign pout[gp][18] = pin[gp][18];  assign sovf[gp*NS+18] = 1'b0;
    assign pout[gp][19] = pin[gp][19];  assign sovf[gp*NS+19] = 1'b0;
    golden_seam_n #(.W(W), .NPAIR(NPAIR)) u_s20 (.node_in(pin[gp][20]),
                      .node_across(pout[gp][20]), .ovf(sovf[gp*NS+20]));
    assign pout[gp][21] = pin[gp][21];  assign sovf[gp*NS+21] = 1'b0;
    assign pout[gp][22] = pin[gp][22];  assign sovf[gp*NS+22] = 1'b0;
    assign pout[gp][23] = pin[gp][23];  assign sovf[gp*NS+23] = 1'b0;
    assign pout[gp][24] = pin[gp][24];  assign sovf[gp*NS+24] = 1'b0;
    golden_seam_n #(.W(W), .NPAIR(NPAIR)) u_s25 (.node_in(pin[gp][25]),
                      .node_across(pout[gp][25]), .ovf(sovf[gp*NS+25]));
    assign pout[gp][26] = pin[gp][26];  assign sovf[gp*NS+26] = 1'b0;
    assign pout[gp][27] = pin[gp][27];  assign sovf[gp*NS+27] = 1'b0;
    assign pout[gp][28] = pin[gp][28];  assign sovf[gp*NS+28] = 1'b0;
    assign pout[gp][29] = pin[gp][29];  assign sovf[gp*NS+29] = 1'b0;
  end endgenerate

  generate for (gp = 0; gp < NP; gp++) begin : pm
    for (gw = 0; gw < NW; gw++) begin : m0
      always_ff @(posedge clk) if (enable)
        pay[((gp+1)%NP)][1][gw] <= pout[gp][0][gw*W +: W];
    end
    for (gw = 0; gw < NW; gw++) begin : m1
      always_ff @(posedge clk) if (enable)
        pay[gp][2][gw] <= pout[gp][1][gw*W +: W];
    end
    for (gw = 0; gw < NW; gw++) begin : m2
      always_ff @(posedge clk) if (enable)
        pay[gp][3][gw] <= pout[gp][2][gw*W +: W];
    end
    for (gw = 0; gw < NW; gw++) begin : m3
      always_ff @(posedge clk) if (enable)
        pay[gp][4][gw] <= pout[gp][3][gw*W +: W];
    end
    for (gw = 0; gw < NW; gw++) begin : m4
      always_ff @(posedge clk) if (enable)
        pay[gp][5][gw] <= pout[gp][4][gw*W +: W];
    end
    for (gw = 0; gw < NW; gw++) begin : m5
      always_ff @(posedge clk) if (enable)
        pay[((gp+1)%NP)][6][gw] <= pout[gp][5][gw*W +: W];
    end
    for (gw = 0; gw < NW; gw++) begin : m6
      always_ff @(posedge clk) if (enable)
        pay[gp][7][gw] <= pout[gp][6][gw*W +: W];
    end
    for (gw = 0; gw < NW; gw++) begin : m7
      always_ff @(posedge clk) if (enable)
        pay[gp][8][gw] <= pout[gp][7][gw*W +: W];
    end
    for (gw = 0; gw < NW; gw++) begin : m8
      always_ff @(posedge clk) if (enable)
        pay[gp][9][gw] <= pout[gp][8][gw*W +: W];
    end
    for (gw = 0; gw < NW; gw++) begin : m9
      always_ff @(posedge clk) if (enable)
        pay[gp][10][gw] <= pout[gp][9][gw*W +: W];
    end
    for (gw = 0; gw < NW; gw++) begin : m10
      always_ff @(posedge clk) if (enable)
        pay[((gp+1)%NP)][11][gw] <= pout[gp][10][gw*W +: W];
    end
    for (gw = 0; gw < NW; gw++) begin : m11
      always_ff @(posedge clk) if (enable)
        pay[gp][12][gw] <= pout[gp][11][gw*W +: W];
    end
    for (gw = 0; gw < NW; gw++) begin : m12
      always_ff @(posedge clk) if (enable)
        pay[gp][13][gw] <= pout[gp][12][gw*W +: W];
    end
    for (gw = 0; gw < NW; gw++) begin : m13
      always_ff @(posedge clk) if (enable)
        pay[gp][14][gw] <= pout[gp][13][gw*W +: W];
    end
    for (gw = 0; gw < NW; gw++) begin : m14
      always_ff @(posedge clk) if (enable)
        pay[gp][15][gw] <= pout[gp][14][gw*W +: W];
    end
    for (gw = 0; gw < NW; gw++) begin : m15
      always_ff @(posedge clk) if (enable)
        pay[((gp+1)%NP)][16][gw] <= pout[gp][15][gw*W +: W];
    end
    for (gw = 0; gw < NW; gw++) begin : m16
      always_ff @(posedge clk) if (enable)
        pay[gp][17][gw] <= pout[gp][16][gw*W +: W];
    end
    for (gw = 0; gw < NW; gw++) begin : m17
      always_ff @(posedge clk) if (enable)
        pay[gp][18][gw] <= pout[gp][17][gw*W +: W];
    end
    for (gw = 0; gw < NW; gw++) begin : m18
      always_ff @(posedge clk) if (enable)
        pay[gp][19][gw] <= pout[gp][18][gw*W +: W];
    end
    for (gw = 0; gw < NW; gw++) begin : m19
      always_ff @(posedge clk) if (enable)
        pay[gp][20][gw] <= pout[gp][19][gw*W +: W];
    end
    for (gw = 0; gw < NW; gw++) begin : m20
      always_ff @(posedge clk) if (enable)
        pay[((gp+1)%NP)][21][gw] <= pout[gp][20][gw*W +: W];
    end
    for (gw = 0; gw < NW; gw++) begin : m21
      always_ff @(posedge clk) if (enable)
        pay[gp][22][gw] <= pout[gp][21][gw*W +: W];
    end
    for (gw = 0; gw < NW; gw++) begin : m22
      always_ff @(posedge clk) if (enable)
        pay[gp][23][gw] <= pout[gp][22][gw*W +: W];
    end
    for (gw = 0; gw < NW; gw++) begin : m23
      always_ff @(posedge clk) if (enable)
        pay[gp][24][gw] <= pout[gp][23][gw*W +: W];
    end
    for (gw = 0; gw < NW; gw++) begin : m24
      always_ff @(posedge clk) if (enable)
        pay[gp][25][gw] <= pout[gp][24][gw*W +: W];
    end
    for (gw = 0; gw < NW; gw++) begin : m25
      always_ff @(posedge clk) if (enable)
        pay[((gp+1)%NP)][26][gw] <= pout[gp][25][gw*W +: W];
    end
    for (gw = 0; gw < NW; gw++) begin : m26
      always_ff @(posedge clk) if (enable)
        pay[gp][27][gw] <= pout[gp][26][gw*W +: W];
    end
    for (gw = 0; gw < NW; gw++) begin : m27
      always_ff @(posedge clk) if (enable)
        pay[gp][28][gw] <= pout[gp][27][gw*W +: W];
    end
    for (gw = 0; gw < NW; gw++) begin : m28
      always_ff @(posedge clk) if (enable)
        pay[gp][29][gw] <= pout[gp][28][gw*W +: W];
    end
    for (gw = 0; gw < NW; gw++) begin : m29
      always_ff @(posedge clk) begin
        if (inj_we && inj_plate == gp[2:0] && inj_word == gw[3:0])
          pay[gp][0][gw] <= inj_data;
        else if (enable) pay[gp][0][gw] <= pout[gp][29][gw*W +: W];
      end
    end
  end endgenerate

  always_ff @(posedge clk) ovf <= |sovf;

  // ---- FIXED TAPS: slot 0 of every orbit / the payload. No mux. ----
  generate for (gp = 0; gp < NP; gp++) begin : tl
    for (go = 0; go < NORB; go++) begin : tlo
      always_ff @(posedge clk) lab_tap[(gp*NORB+go)*NB +: NB] <= lab[gp][go][0];
    end
    for (gw = 0; gw < NW; gw++) begin : tpw
      always_ff @(posedge clk) pay_tap[(gp*NW+gw)*W +: W] <= pay[gp][0][gw];
    end
  end endgenerate
endmodule
`default_nettype wire
