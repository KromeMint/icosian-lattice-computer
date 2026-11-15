// ============================================================================
// golden_orbit.sv -- the CO's architecture: a STATIC PERMUTATIVE layer plus ONE
// INJECTABLE point. Generated 011812Z NOV 26.
//
// ⛔ WHY THIS REPLACES golden_cell6's payload. I made all 648 payload words writable --
//    a 2:1 mux on every register plus a 648-way address decode -- and LUT went
//    4,248 -> 15,358. The CO: "there should only need to be a writable injection method.
//    that is why we have the static permutative layer and the injectable one."
//    ⇒ ONE injection point. The permutation distributes it. perturb -> tick-shift -> recall.
//
// ⚑ MEASURED STRUCTURE THAT MAKES THIS WORK: the in-plate node map is FOUR 30-ORBITS, and
//    the 12 seam crossings fall in only TWO of them -- 6 in orbit 0, 6 in orbit 3, ZERO in
//    orbits 1 and 2. So orbits 0 and 3 are TRANSPORT orbits and 1,2 are RESIDENT.
//    A payload on orbit 0 visits 30 nodes and advances 6 plates per 30-tick cycle.
//    THAT is the "6" of order = 30*NP/gcd(6,NP), localised to an orbit.
//
// Payload: 30 orbit slots x 9 words (four Z[phi] pairs = one quaternion, plus scale).
// At the 6 crossing slots the value passes through the SHIPPED golden_seam_node
// (sigma then x phi^2, i.e. b <- a-b) AND moves to plate (p+1)%NP. Elsewhere it just shifts.
// ⛔ No multiplier. No per-register mux. One injection mux, 9 words wide.
// ============================================================================
`default_nettype none

module golden_orbit #(parameter int W = 8, parameter int NP = 6, parameter int NS = 30) (
    input  var logic clk,
    input  var logic enable,
    // THE ONE WRITABLE PATH -- injection at orbit slot 0 of a selected plate
    input  var logic                 inj_we,
    input  var logic [2:0]           inj_plate,
    input  var logic [3:0]           inj_word,
    input  var logic signed [W-1:0]  inj_data,
    // readout
    input  var logic [2:0]           rd_plate,
    input  var logic [4:0]           rd_slot,
    input  var logic [3:0]           rd_word,
    output var logic signed [W-1:0]  rd_q,
    output var logic                 ovf);

  logic signed [W-1:0] pay [0:NP-1][0:NS-1][0:8];
  logic signed [9*W-1:0] nin  [0:NP-1][0:NS-1];
  logic signed [9*W-1:0] nout [0:NP-1][0:NS-1];
  logic [NP*NS-1:0] sovf;

  genvar gp, gs, gw;
  generate
    for (gp = 0; gp < NP; gp++) begin : pl
      for (gs = 0; gs < NS; gs++) begin : sl
        for (gw = 0; gw < 9; gw++) begin : pk
          assign nin[gp][gs][gw*W +: W] = pay[gp][gs][gw];
        end
      end
    end
  endgenerate
  // seam applied ONLY at the crossing slots; the rest is pure shift (0 logic)
  generate
    for (gp = 0; gp < NP; gp++) begin : sm
      golden_seam_node #(.W(W)) u_s0 (.node_in(nin[gp][0]), .node_across(nout[gp][0]),
                                        .node_back(), .ovf(sovf[gp*NS+0]));
      assign nout[gp][1] = nin[gp][1];  assign sovf[gp*NS+1] = 1'b0;
      assign nout[gp][2] = nin[gp][2];  assign sovf[gp*NS+2] = 1'b0;
      assign nout[gp][3] = nin[gp][3];  assign sovf[gp*NS+3] = 1'b0;
      assign nout[gp][4] = nin[gp][4];  assign sovf[gp*NS+4] = 1'b0;
      golden_seam_node #(.W(W)) u_s5 (.node_in(nin[gp][5]), .node_across(nout[gp][5]),
                                        .node_back(), .ovf(sovf[gp*NS+5]));
      assign nout[gp][6] = nin[gp][6];  assign sovf[gp*NS+6] = 1'b0;
      assign nout[gp][7] = nin[gp][7];  assign sovf[gp*NS+7] = 1'b0;
      assign nout[gp][8] = nin[gp][8];  assign sovf[gp*NS+8] = 1'b0;
      assign nout[gp][9] = nin[gp][9];  assign sovf[gp*NS+9] = 1'b0;
      golden_seam_node #(.W(W)) u_s10 (.node_in(nin[gp][10]), .node_across(nout[gp][10]),
                                        .node_back(), .ovf(sovf[gp*NS+10]));
      assign nout[gp][11] = nin[gp][11];  assign sovf[gp*NS+11] = 1'b0;
      assign nout[gp][12] = nin[gp][12];  assign sovf[gp*NS+12] = 1'b0;
      assign nout[gp][13] = nin[gp][13];  assign sovf[gp*NS+13] = 1'b0;
      assign nout[gp][14] = nin[gp][14];  assign sovf[gp*NS+14] = 1'b0;
      golden_seam_node #(.W(W)) u_s15 (.node_in(nin[gp][15]), .node_across(nout[gp][15]),
                                        .node_back(), .ovf(sovf[gp*NS+15]));
      assign nout[gp][16] = nin[gp][16];  assign sovf[gp*NS+16] = 1'b0;
      assign nout[gp][17] = nin[gp][17];  assign sovf[gp*NS+17] = 1'b0;
      assign nout[gp][18] = nin[gp][18];  assign sovf[gp*NS+18] = 1'b0;
      assign nout[gp][19] = nin[gp][19];  assign sovf[gp*NS+19] = 1'b0;
      golden_seam_node #(.W(W)) u_s20 (.node_in(nin[gp][20]), .node_across(nout[gp][20]),
                                        .node_back(), .ovf(sovf[gp*NS+20]));
      assign nout[gp][21] = nin[gp][21];  assign sovf[gp*NS+21] = 1'b0;
      assign nout[gp][22] = nin[gp][22];  assign sovf[gp*NS+22] = 1'b0;
      assign nout[gp][23] = nin[gp][23];  assign sovf[gp*NS+23] = 1'b0;
      assign nout[gp][24] = nin[gp][24];  assign sovf[gp*NS+24] = 1'b0;
      golden_seam_node #(.W(W)) u_s25 (.node_in(nin[gp][25]), .node_across(nout[gp][25]),
                                        .node_back(), .ovf(sovf[gp*NS+25]));
      assign nout[gp][26] = nin[gp][26];  assign sovf[gp*NS+26] = 1'b0;
      assign nout[gp][27] = nin[gp][27];  assign sovf[gp*NS+27] = 1'b0;
      assign nout[gp][28] = nin[gp][28];  assign sovf[gp*NS+28] = 1'b0;
      assign nout[gp][29] = nin[gp][29];  assign sovf[gp*NS+29] = 1'b0;
    end
  endgenerate

  // the STATIC PERMUTATIVE layer: slot i -> slot i+1; crossing slots also go to plate+1
  generate
    for (gp = 0; gp < NP; gp++) begin : mv
      for (gw = 0; gw < 9; gw++) begin : m0
        always_ff @(posedge clk) if (enable)
          pay[((gp+1)%NP)][1][gw] <= nout[gp][0][gw*W +: W];
      end
      for (gw = 0; gw < 9; gw++) begin : m1
        always_ff @(posedge clk) if (enable)
          pay[gp][2][gw] <= nout[gp][1][gw*W +: W];
      end
      for (gw = 0; gw < 9; gw++) begin : m2
        always_ff @(posedge clk) if (enable)
          pay[gp][3][gw] <= nout[gp][2][gw*W +: W];
      end
      for (gw = 0; gw < 9; gw++) begin : m3
        always_ff @(posedge clk) if (enable)
          pay[gp][4][gw] <= nout[gp][3][gw*W +: W];
      end
      for (gw = 0; gw < 9; gw++) begin : m4
        always_ff @(posedge clk) if (enable)
          pay[gp][5][gw] <= nout[gp][4][gw*W +: W];
      end
      for (gw = 0; gw < 9; gw++) begin : m5
        always_ff @(posedge clk) if (enable)
          pay[((gp+1)%NP)][6][gw] <= nout[gp][5][gw*W +: W];
      end
      for (gw = 0; gw < 9; gw++) begin : m6
        always_ff @(posedge clk) if (enable)
          pay[gp][7][gw] <= nout[gp][6][gw*W +: W];
      end
      for (gw = 0; gw < 9; gw++) begin : m7
        always_ff @(posedge clk) if (enable)
          pay[gp][8][gw] <= nout[gp][7][gw*W +: W];
      end
      for (gw = 0; gw < 9; gw++) begin : m8
        always_ff @(posedge clk) if (enable)
          pay[gp][9][gw] <= nout[gp][8][gw*W +: W];
      end
      for (gw = 0; gw < 9; gw++) begin : m9
        always_ff @(posedge clk) if (enable)
          pay[gp][10][gw] <= nout[gp][9][gw*W +: W];
      end
      for (gw = 0; gw < 9; gw++) begin : m10
        always_ff @(posedge clk) if (enable)
          pay[((gp+1)%NP)][11][gw] <= nout[gp][10][gw*W +: W];
      end
      for (gw = 0; gw < 9; gw++) begin : m11
        always_ff @(posedge clk) if (enable)
          pay[gp][12][gw] <= nout[gp][11][gw*W +: W];
      end
      for (gw = 0; gw < 9; gw++) begin : m12
        always_ff @(posedge clk) if (enable)
          pay[gp][13][gw] <= nout[gp][12][gw*W +: W];
      end
      for (gw = 0; gw < 9; gw++) begin : m13
        always_ff @(posedge clk) if (enable)
          pay[gp][14][gw] <= nout[gp][13][gw*W +: W];
      end
      for (gw = 0; gw < 9; gw++) begin : m14
        always_ff @(posedge clk) if (enable)
          pay[gp][15][gw] <= nout[gp][14][gw*W +: W];
      end
      for (gw = 0; gw < 9; gw++) begin : m15
        always_ff @(posedge clk) if (enable)
          pay[((gp+1)%NP)][16][gw] <= nout[gp][15][gw*W +: W];
      end
      for (gw = 0; gw < 9; gw++) begin : m16
        always_ff @(posedge clk) if (enable)
          pay[gp][17][gw] <= nout[gp][16][gw*W +: W];
      end
      for (gw = 0; gw < 9; gw++) begin : m17
        always_ff @(posedge clk) if (enable)
          pay[gp][18][gw] <= nout[gp][17][gw*W +: W];
      end
      for (gw = 0; gw < 9; gw++) begin : m18
        always_ff @(posedge clk) if (enable)
          pay[gp][19][gw] <= nout[gp][18][gw*W +: W];
      end
      for (gw = 0; gw < 9; gw++) begin : m19
        always_ff @(posedge clk) if (enable)
          pay[gp][20][gw] <= nout[gp][19][gw*W +: W];
      end
      for (gw = 0; gw < 9; gw++) begin : m20
        always_ff @(posedge clk) if (enable)
          pay[((gp+1)%NP)][21][gw] <= nout[gp][20][gw*W +: W];
      end
      for (gw = 0; gw < 9; gw++) begin : m21
        always_ff @(posedge clk) if (enable)
          pay[gp][22][gw] <= nout[gp][21][gw*W +: W];
      end
      for (gw = 0; gw < 9; gw++) begin : m22
        always_ff @(posedge clk) if (enable)
          pay[gp][23][gw] <= nout[gp][22][gw*W +: W];
      end
      for (gw = 0; gw < 9; gw++) begin : m23
        always_ff @(posedge clk) if (enable)
          pay[gp][24][gw] <= nout[gp][23][gw*W +: W];
      end
      for (gw = 0; gw < 9; gw++) begin : m24
        always_ff @(posedge clk) if (enable)
          pay[gp][25][gw] <= nout[gp][24][gw*W +: W];
      end
      for (gw = 0; gw < 9; gw++) begin : m25
        always_ff @(posedge clk) if (enable)
          pay[((gp+1)%NP)][26][gw] <= nout[gp][25][gw*W +: W];
      end
      for (gw = 0; gw < 9; gw++) begin : m26
        always_ff @(posedge clk) if (enable)
          pay[gp][27][gw] <= nout[gp][26][gw*W +: W];
      end
      for (gw = 0; gw < 9; gw++) begin : m27
        always_ff @(posedge clk) if (enable)
          pay[gp][28][gw] <= nout[gp][27][gw*W +: W];
      end
      for (gw = 0; gw < 9; gw++) begin : m28
        always_ff @(posedge clk) if (enable)
          pay[gp][29][gw] <= nout[gp][28][gw*W +: W];
      end
      for (gw = 0; gw < 9; gw++) begin : m29
        // slot 0 is the INJECTION point: the only writable register
        always_ff @(posedge clk) begin
          if (inj_we && inj_plate == gp[2:0] && inj_word == gw[3:0])
            pay[gp][0][gw] <= inj_data;
          else if (enable)
            pay[gp][0][gw] <= nout[gp][29][gw*W +: W];
        end
      end
    end
  endgenerate

  always_ff @(posedge clk) ovf <= |sovf;

  // readout: 30:1 then 9:1 then NP:1
  logic signed [W-1:0] pr [0:NP-1];
  generate for (gp = 0; gp < NP; gp++) begin : rdp
    logic signed [W-1:0] v;
    always_comb begin
      v = '0;
      for (int s2 = 0; s2 < NS; s2++)
        for (int w2 = 0; w2 < 9; w2++)
          if (rd_slot == s2[4:0] && rd_word == w2[3:0]) v = pay[gp][s2][w2];
    end
    logic signed [W-1:0] r; always_ff @(posedge clk) r <= v; assign pr[gp] = r;
  end endgenerate
  logic signed [W-1:0] ps;
  always_comb begin
    ps = '0;
    for (int q = 0; q < NP; q++) if (rd_plate == q[2:0]) ps = pr[q];
  end
  always_ff @(posedge clk) rd_q <= ps;
endmodule
`default_nettype wire
