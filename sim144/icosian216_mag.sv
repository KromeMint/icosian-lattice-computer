`timescale 1ns/1ps
// icosian216_mag — THE MAGNITUDE VIEW ON THE ROUTED 216. Second view, added to the carrier.
//
// `icosian216_rd` already gives a flat indexed readout: {sel[5:0] cell, rd_plate[2:0],
// rd_node[6:0]} -> one 7-bit label `rd_q`. That label IS C^t of the seed at the selected
// position, so the overlap of a FIXED tap against rd_q is the lag-t fringe — the HOW MUCH view
// over the same bits the WHERE view is already reading. No extra state, no second copy.
//
// The four taps are the Q8 cross-links {0,58,61,119} = {-1,-j,+j,+1}: two antipodal AXIS pairs,
// one nonzero component each. MEASURED: as LITERAL CA/CB params that is 208 LUT / 0 FF / 0 DSP
// per tap, because 3 of 4 golden_mul_cp instances fold to nothing and the survivor is a shift.
// A dialable-index version costs 2,002 LUT + 48 DSP; a parameterised INDEX still costs 48 DSP.
//
// `in_alph` is the alphabet self-cert: the overlap of two legal carrier values can only take the
// five golden magnitudes, so anything else is impossible for legal data. Sticky, so a single
// corrupt tick latches. This is detection at ZERO added bits — the constraint is the geometry.
`default_nettype none
module icosian216_mag #(parameter int NB=7, parameter int NCELL=36) (
    input  var logic clk, enable, rst,
    input  var logic [5:0] sel, input var logic [2:0] rd_plate, input var logic [6:0] rd_node,
    input  var logic cap,
    output var logic [NB-1:0] rd_q,
    output var logic eq, nz,
    output var logic [11:0] mag4,        // four 3-bit golden magnitude codes
    output var logic [3:0]  alph4,       // per-tap alphabet self-cert
    output var logic alph_sticky);       // latched: any tap ever left the alphabet
  icosian216_rd #(.NB(NB), .NCELL(NCELL)) u_eng (
      .clk(clk), .enable(enable), .sel(sel), .rd_plate(rd_plate), .rd_node(rd_node),
      .cap(cap), .rd_q(rd_q), .eq(eq), .nz(nz));

  logic signed [31:0] da0,db0, da1,db1, da2,db2, da3,db3;
  logic [2:0] m0,m1,m2,m3; logic a0,a1,a2,a3;
  magnitude_tap_const_0   #(.W(32)) t0 (.nj(rd_q), .dot_a(da0), .dot_b(db0), .mag(m0), .in_alph(a0));
  magnitude_tap_const_58  #(.W(32)) t1 (.nj(rd_q), .dot_a(da1), .dot_b(db1), .mag(m1), .in_alph(a1));
  magnitude_tap_const_61  #(.W(32)) t2 (.nj(rd_q), .dot_a(da2), .dot_b(db2), .mag(m2), .in_alph(a2));
  magnitude_tap_const_119 #(.W(32)) t3 (.nj(rd_q), .dot_a(da3), .dot_b(db3), .mag(m3), .in_alph(a3));

  assign mag4  = {m3,m2,m1,m0};
  assign alph4 = {a3,a2,a1,a0};
  always_ff @(posedge clk) alph_sticky <= rst ? 1'b1 : (alph_sticky & a0 & a1 & a2 & a3);
endmodule
`default_nettype wire
