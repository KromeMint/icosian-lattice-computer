`timescale 1ns/1ps
// THE 216 WITH ITS MAGNITUDE VIEW — first time the HOW MUCH engine sits on the carrier.
//
// magnitude_cpu is a CONSTANT MESH over the 120 node identities: |<U_i,U_j>|^2 for a node and its
// C^lag image, classified into the golden alphabet {0, 1/(4phi^2), 1/4, phi^2/4, 1}. It is
// combinational and reads machine_init.hex, so it does NOT scale with plate count — ONE instance
// serves all 216 plates. That is what makes it addable at any scale.
//
// MEASURED THIS WATCH: at the 8 UNBALANCED lags the magnitude classes are SET-IDENTICAL to the
// four H30 tick-loops; at the 8 BALANCED lags (0,15)(3,12)(5,10)(6,9) the whole mesh collapses to
// one magnitude. So the same engine answers HOW MUCH (balanced) and WHERE/which-loop (unbalanced).
// select_cpu names this: "bank[1:0] (tick-loop, from magnitude+lag)".
//
// Readout is NARROW on purpose: a 32-bit verdict, not state. The wide observe fabric is what sank
// the earlier 4-engine build and what put this host 1 minute from an earlyoom kill tonight.
`default_nettype none
module ring216_magnitude_top #(parameter int NP=108, parameter int NB=7) (
    input  var logic clk, rst, enable,
    input  var logic [6:0] rd_node,      // which carrier node to interrogate
    input  var logic [3:0] lag,          // the C^k knob: balanced -> global, unbalanced -> loop-id
    output var logic [31:0] status);
  localparam int N = NP*120;
  logic [N*NB-1:0] seed, fwd_s, inv_s;
  genvar gp,gn;
  generate for (gp=0;gp<NP;gp=gp+1) for (gn=0;gn<120;gn=gn+1)
    assign seed[(gp*120+gn)*NB +: NB] = gn[NB-1:0];
  endgenerate
  logic loaded; always_ff @(posedge clk) loaded <= rst ? 1'b0 : 1'b1;
  wire load = ~loaded & ~rst;

  ring216_fwd #(.NP(NP),.NB(NB)) u_f (.clk,.rst,.load,.enable,
      .inj_en(1'b0),.inj_gnode('0),.inj_val('0),.seed(seed),.state(fwd_s));
  ring216_inv #(.NP(NP),.NB(NB)) u_i (.clk,.rst,.load,.enable,
      .inj_en(1'b0),.inj_gnode('0),.inj_val('0),.seed(seed),.state(inv_s));

  // ---- THE MAGNITUDE VIEW: one constant mesh, plate-independent ----
  // interrogate (rd_node, C^lag(rd_node)) via the barrel's node image carried in the fwd state
  logic [6:0] nj;
  assign nj = fwd_s[rd_node*NB +: NB];          // where rd_node's label has travelled = its C^t image
  logic signed [31:0] dot_a, dot_b;
  logic [2:0] mag; logic in_alph;
  magnitude_cpu #(.W(32)) u_mag (.ni(rd_node), .nj(nj), .dot_a(dot_a), .dot_b(dot_b),
                                 .mag(mag), .in_alph(in_alph));
  // sticky alphabet self-cert: in_alph must NEVER drop
  logic alph_sticky; always_ff @(posedge clk) alph_sticky <= rst ? 1'b1 : (alph_sticky & in_alph);
  // the 4 Q8 taps, fwd vs inv agreement
  localparam int unsigned TAP [0:3] = '{0,58,61,119};
  logic [3:0] agree;
  generate for (gn=0;gn<4;gn=gn+1) begin: tp
    assign agree[gn] = (fwd_s[TAP[gn]*NB +: NB] == inv_s[TAP[gn]*NB +: NB]);
  end endgenerate
  logic [4:0] t; always_ff @(posedge clk) t <= rst ? 5'd0 : (enable ? ((t==5'd29)?5'd0:t+5'd1) : t);

  assign status = { 12'd0, in_alph, alph_sticky, mag, nj, agree, t };
endmodule
`default_nettype wire
