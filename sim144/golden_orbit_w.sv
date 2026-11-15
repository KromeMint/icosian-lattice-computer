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

// Width-parameterised seam over NPAIR Z[phi] pairs + 1 scale word.
// Closed form from golden_seam.sv: across = (a, a-b). ONE SUBTRACT per pair.
// ovf is the a-b width check (SPEC-0039), per pair, OR-ed.
module golden_seam_n #(parameter int W = 8, parameter int NPAIR = 4) (
    // ⛔ `var` is REQUIRED: this module sits under `default_nettype none`. Verilator
    //   --lint-only accepted it; Vivado rejected it. Verilator lint is NOT a Vivado gate.
    input  var logic signed [(2*NPAIR+1)*W-1:0] node_in,
    output var logic signed [(2*NPAIR+1)*W-1:0] node_across,
    output var logic                            ovf);
  logic [NPAIR-1:0] po;
  genvar c;
  generate for (c = 0; c < NPAIR; c++) begin : pr
    wire signed [W-1:0] a = node_in[(2*c  )*W +: W];
    wire signed [W-1:0] b = node_in[(2*c+1)*W +: W];
    wire signed [W:0]   d = {a[W-1], a} - {b[W-1], b};
    assign node_across[(2*c  )*W +: W] = a;
    assign node_across[(2*c+1)*W +: W] = d[W-1:0];
    assign po[c] = (d != {{1{d[W-1]}}, d[W-1:0]});
  end endgenerate
  assign node_across[2*NPAIR*W +: W] = node_in[2*NPAIR*W +: W];   // scale passes through
  assign ovf = |po;
endmodule


module golden_orbit_tap #(parameter int W = 8, parameter int NP = 6, parameter int NS = 30,
                          parameter int NPAIR = 4, parameter int NW = 2*NPAIR+1) (
    input  var logic clk,
    input  var logic enable,
    // THE ONE WRITABLE PATH -- injection at orbit slot 0 of a selected plate
    input  var logic                 inj_we,
    input  var logic [2:0]           inj_plate,
    input  var logic [3:0]           inj_word,
    input  var logic signed [W-1:0]  inj_data,
    // readout
    // extraction is a FIXED TAP: the 9 words at slot TAP of every plate, no mux
    output var logic [NP*NW*W-1:0]   tap_q,
    output var logic                 ovf);

  logic signed [W-1:0] pay [0:NP-1][0:NS-1][0:NW-1];
  logic signed [NW*W-1:0] nin  [0:NP-1][0:NS-1];
  logic signed [NW*W-1:0] nout [0:NP-1][0:NS-1];
  logic [NP*NS-1:0] sovf;

  genvar gp, gs, gw;
  generate
    for (gp = 0; gp < NP; gp++) begin : pl
      for (gs = 0; gs < NS; gs++) begin : sl
        for (gw = 0; gw < NW; gw++) begin : pk
          assign nin[gp][gs][gw*W +: W] = pay[gp][gs][gw];
        end
      end
    end
  endgenerate
  // seam applied ONLY at the crossing slots; the rest is pure shift (0 logic)
  generate
    for (gp = 0; gp < NP; gp++) begin : sm
      golden_seam_n #(.W(W), .NPAIR(NPAIR)) u_s0 (.node_in(nin[gp][0]),
                        .node_across(nout[gp][0]), .ovf(sovf[gp*NS+0]));
      assign nout[gp][1] = nin[gp][1];  assign sovf[gp*NS+1] = 1'b0;
      assign nout[gp][2] = nin[gp][2];  assign sovf[gp*NS+2] = 1'b0;
      assign nout[gp][3] = nin[gp][3];  assign sovf[gp*NS+3] = 1'b0;
      assign nout[gp][4] = nin[gp][4];  assign sovf[gp*NS+4] = 1'b0;
      golden_seam_n #(.W(W), .NPAIR(NPAIR)) u_s5 (.node_in(nin[gp][5]),
                        .node_across(nout[gp][5]), .ovf(sovf[gp*NS+5]));
      assign nout[gp][6] = nin[gp][6];  assign sovf[gp*NS+6] = 1'b0;
      assign nout[gp][7] = nin[gp][7];  assign sovf[gp*NS+7] = 1'b0;
      assign nout[gp][8] = nin[gp][8];  assign sovf[gp*NS+8] = 1'b0;
      assign nout[gp][9] = nin[gp][9];  assign sovf[gp*NS+9] = 1'b0;
      golden_seam_n #(.W(W), .NPAIR(NPAIR)) u_s10 (.node_in(nin[gp][10]),
                        .node_across(nout[gp][10]), .ovf(sovf[gp*NS+10]));
      assign nout[gp][11] = nin[gp][11];  assign sovf[gp*NS+11] = 1'b0;
      assign nout[gp][12] = nin[gp][12];  assign sovf[gp*NS+12] = 1'b0;
      assign nout[gp][13] = nin[gp][13];  assign sovf[gp*NS+13] = 1'b0;
      assign nout[gp][14] = nin[gp][14];  assign sovf[gp*NS+14] = 1'b0;
      golden_seam_n #(.W(W), .NPAIR(NPAIR)) u_s15 (.node_in(nin[gp][15]),
                        .node_across(nout[gp][15]), .ovf(sovf[gp*NS+15]));
      assign nout[gp][16] = nin[gp][16];  assign sovf[gp*NS+16] = 1'b0;
      assign nout[gp][17] = nin[gp][17];  assign sovf[gp*NS+17] = 1'b0;
      assign nout[gp][18] = nin[gp][18];  assign sovf[gp*NS+18] = 1'b0;
      assign nout[gp][19] = nin[gp][19];  assign sovf[gp*NS+19] = 1'b0;
      golden_seam_n #(.W(W), .NPAIR(NPAIR)) u_s20 (.node_in(nin[gp][20]),
                        .node_across(nout[gp][20]), .ovf(sovf[gp*NS+20]));
      assign nout[gp][21] = nin[gp][21];  assign sovf[gp*NS+21] = 1'b0;
      assign nout[gp][22] = nin[gp][22];  assign sovf[gp*NS+22] = 1'b0;
      assign nout[gp][23] = nin[gp][23];  assign sovf[gp*NS+23] = 1'b0;
      assign nout[gp][24] = nin[gp][24];  assign sovf[gp*NS+24] = 1'b0;
      golden_seam_n #(.W(W), .NPAIR(NPAIR)) u_s25 (.node_in(nin[gp][25]),
                        .node_across(nout[gp][25]), .ovf(sovf[gp*NS+25]));
      assign nout[gp][26] = nin[gp][26];  assign sovf[gp*NS+26] = 1'b0;
      assign nout[gp][27] = nin[gp][27];  assign sovf[gp*NS+27] = 1'b0;
      assign nout[gp][28] = nin[gp][28];  assign sovf[gp*NS+28] = 1'b0;
      assign nout[gp][29] = nin[gp][29];  assign sovf[gp*NS+29] = 1'b0;
    end
  endgenerate

  // the STATIC PERMUTATIVE layer: slot i -> slot i+1; crossing slots also go to plate+1
  generate
    for (gp = 0; gp < NP; gp++) begin : mv
      for (gw = 0; gw < NW; gw++) begin : m0
        always_ff @(posedge clk) if (enable)
          pay[((gp+1)%NP)][1][gw] <= nout[gp][0][gw*W +: W];
      end
      for (gw = 0; gw < NW; gw++) begin : m1
        always_ff @(posedge clk) if (enable)
          pay[gp][2][gw] <= nout[gp][1][gw*W +: W];
      end
      for (gw = 0; gw < NW; gw++) begin : m2
        always_ff @(posedge clk) if (enable)
          pay[gp][3][gw] <= nout[gp][2][gw*W +: W];
      end
      for (gw = 0; gw < NW; gw++) begin : m3
        always_ff @(posedge clk) if (enable)
          pay[gp][4][gw] <= nout[gp][3][gw*W +: W];
      end
      for (gw = 0; gw < NW; gw++) begin : m4
        always_ff @(posedge clk) if (enable)
          pay[gp][5][gw] <= nout[gp][4][gw*W +: W];
      end
      for (gw = 0; gw < NW; gw++) begin : m5
        always_ff @(posedge clk) if (enable)
          pay[((gp+1)%NP)][6][gw] <= nout[gp][5][gw*W +: W];
      end
      for (gw = 0; gw < NW; gw++) begin : m6
        always_ff @(posedge clk) if (enable)
          pay[gp][7][gw] <= nout[gp][6][gw*W +: W];
      end
      for (gw = 0; gw < NW; gw++) begin : m7
        always_ff @(posedge clk) if (enable)
          pay[gp][8][gw] <= nout[gp][7][gw*W +: W];
      end
      for (gw = 0; gw < NW; gw++) begin : m8
        always_ff @(posedge clk) if (enable)
          pay[gp][9][gw] <= nout[gp][8][gw*W +: W];
      end
      for (gw = 0; gw < NW; gw++) begin : m9
        always_ff @(posedge clk) if (enable)
          pay[gp][10][gw] <= nout[gp][9][gw*W +: W];
      end
      for (gw = 0; gw < NW; gw++) begin : m10
        always_ff @(posedge clk) if (enable)
          pay[((gp+1)%NP)][11][gw] <= nout[gp][10][gw*W +: W];
      end
      for (gw = 0; gw < NW; gw++) begin : m11
        always_ff @(posedge clk) if (enable)
          pay[gp][12][gw] <= nout[gp][11][gw*W +: W];
      end
      for (gw = 0; gw < NW; gw++) begin : m12
        always_ff @(posedge clk) if (enable)
          pay[gp][13][gw] <= nout[gp][12][gw*W +: W];
      end
      for (gw = 0; gw < NW; gw++) begin : m13
        always_ff @(posedge clk) if (enable)
          pay[gp][14][gw] <= nout[gp][13][gw*W +: W];
      end
      for (gw = 0; gw < NW; gw++) begin : m14
        always_ff @(posedge clk) if (enable)
          pay[gp][15][gw] <= nout[gp][14][gw*W +: W];
      end
      for (gw = 0; gw < NW; gw++) begin : m15
        always_ff @(posedge clk) if (enable)
          pay[((gp+1)%NP)][16][gw] <= nout[gp][15][gw*W +: W];
      end
      for (gw = 0; gw < NW; gw++) begin : m16
        always_ff @(posedge clk) if (enable)
          pay[gp][17][gw] <= nout[gp][16][gw*W +: W];
      end
      for (gw = 0; gw < NW; gw++) begin : m17
        always_ff @(posedge clk) if (enable)
          pay[gp][18][gw] <= nout[gp][17][gw*W +: W];
      end
      for (gw = 0; gw < NW; gw++) begin : m18
        always_ff @(posedge clk) if (enable)
          pay[gp][19][gw] <= nout[gp][18][gw*W +: W];
      end
      for (gw = 0; gw < NW; gw++) begin : m19
        always_ff @(posedge clk) if (enable)
          pay[gp][20][gw] <= nout[gp][19][gw*W +: W];
      end
      for (gw = 0; gw < NW; gw++) begin : m20
        always_ff @(posedge clk) if (enable)
          pay[((gp+1)%NP)][21][gw] <= nout[gp][20][gw*W +: W];
      end
      for (gw = 0; gw < NW; gw++) begin : m21
        always_ff @(posedge clk) if (enable)
          pay[gp][22][gw] <= nout[gp][21][gw*W +: W];
      end
      for (gw = 0; gw < NW; gw++) begin : m22
        always_ff @(posedge clk) if (enable)
          pay[gp][23][gw] <= nout[gp][22][gw*W +: W];
      end
      for (gw = 0; gw < NW; gw++) begin : m23
        always_ff @(posedge clk) if (enable)
          pay[gp][24][gw] <= nout[gp][23][gw*W +: W];
      end
      for (gw = 0; gw < NW; gw++) begin : m24
        always_ff @(posedge clk) if (enable)
          pay[gp][25][gw] <= nout[gp][24][gw*W +: W];
      end
      for (gw = 0; gw < NW; gw++) begin : m25
        always_ff @(posedge clk) if (enable)
          pay[((gp+1)%NP)][26][gw] <= nout[gp][25][gw*W +: W];
      end
      for (gw = 0; gw < NW; gw++) begin : m26
        always_ff @(posedge clk) if (enable)
          pay[gp][27][gw] <= nout[gp][26][gw*W +: W];
      end
      for (gw = 0; gw < NW; gw++) begin : m27
        always_ff @(posedge clk) if (enable)
          pay[gp][28][gw] <= nout[gp][27][gw*W +: W];
      end
      for (gw = 0; gw < NW; gw++) begin : m28
        always_ff @(posedge clk) if (enable)
          pay[gp][29][gw] <= nout[gp][28][gw*W +: W];
      end
      for (gw = 0; gw < NW; gw++) begin : m29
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

  // ---- FIXED TAP, not a random-access mux ----
  // ⛔ The 30:1 x 9:1 x NP:1 readout was the mirror image of the all-writable mistake:
  //   one injection point implies ONE EXTRACTION POINT. The payload CIRCULATES, so every
  //   word passes a fixed slot within 30 ticks -- a tap sees everything with zero mux.
  // ⚑ This is the already-verified board answer: "4 nodes from the Re=0 icosidodecahedron,
  //   ONE PER LOOP: minimal tap, zero new routing." One tap per orbit, per plate.
  localparam int TAP = 0;
  generate for (gp = 0; gp < NP; gp++) begin : tp
    for (gw = 0; gw < NW; gw++) begin : tw
      always_ff @(posedge clk) tap_q[gp*NW*W + gw*W +: W] <= pay[gp][TAP][gw];
    end
  end endgenerate
endmodule
`default_nettype wire
