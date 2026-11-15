`timescale 1ns/1ps
// GENERATED -- node192_inv: 96 plates, 192 total = 16 engines.
`default_nettype none
module node192_inv #(parameter int NP=96, parameter int NB=7) (
    input  var logic clk, enable,
    input  var logic [3:0] inj_en,
    input  var logic [4*NB-1:0] inj_val,
    output var logic [NP*8*NB-1:0] tap,
    // ⛔ WITHOUT THIS the label engine prunes to 7% of itself: unobserved state is
    //   correctly deleted. node216_fwd has it; I dropped it when generating node192.
    //   DIAGNOSTIC: FF far below projection == pruning.
    output var logic [NP*120*NB-1:0] state_o);

  logic [NP*120*NB-1:0] state, nxt;

  always_comb begin
    nxt = state;
    for (int p=0; p<NP; p++) begin
      nxt[(p*120+116)*NB +: NB] = state[(p*120+0)*NB +: NB];
      nxt[(((p+95)%NP)*120+106)*NB +: NB] = state[(p*120+1)*NB +: NB];
      nxt[(p*120+84)*NB +: NB] = state[(p*120+2)*NB +: NB];
      nxt[(p*120+104)*NB +: NB] = state[(p*120+3)*NB +: NB];
      nxt[(p*120+102)*NB +: NB] = state[(p*120+4)*NB +: NB];
      nxt[(p*120+118)*NB +: NB] = state[(p*120+5)*NB +: NB];
      nxt[(p*120+117)*NB +: NB] = state[(p*120+6)*NB +: NB];
      nxt[(p*120+98)*NB +: NB] = state[(p*120+7)*NB +: NB];
      nxt[(p*120+96)*NB +: NB] = state[(p*120+8)*NB +: NB];
      nxt[(p*120+114)*NB +: NB] = state[(p*120+9)*NB +: NB];
      nxt[(p*120+112)*NB +: NB] = state[(p*120+10)*NB +: NB];
      nxt[(((p+95)%NP)*120+119)*NB +: NB] = state[(p*120+11)*NB +: NB];
      nxt[(p*120+110)*NB +: NB] = state[(p*120+12)*NB +: NB];
      nxt[(p*120+73)*NB +: NB] = state[(p*120+13)*NB +: NB];
      nxt[(p*120+71)*NB +: NB] = state[(p*120+14)*NB +: NB];
      nxt[(p*120+86)*NB +: NB] = state[(p*120+15)*NB +: NB];
      nxt[(p*120+85)*NB +: NB] = state[(p*120+16)*NB +: NB];
      nxt[(p*120+65)*NB +: NB] = state[(p*120+17)*NB +: NB];
      nxt[(p*120+63)*NB +: NB] = state[(p*120+18)*NB +: NB];
      nxt[(p*120+105)*NB +: NB] = state[(p*120+19)*NB +: NB];
      nxt[(p*120+60)*NB +: NB] = state[(p*120+20)*NB +: NB];
      nxt[(p*120+100)*NB +: NB] = state[(p*120+21)*NB +: NB];
      nxt[(p*120+99)*NB +: NB] = state[(p*120+22)*NB +: NB];
      nxt[(p*120+82)*NB +: NB] = state[(p*120+23)*NB +: NB];
      nxt[(p*120+80)*NB +: NB] = state[(p*120+24)*NB +: NB];
      nxt[(p*120+115)*NB +: NB] = state[(p*120+25)*NB +: NB];
      nxt[(p*120+78)*NB +: NB] = state[(p*120+26)*NB +: NB];
      nxt[(p*120+113)*NB +: NB] = state[(p*120+27)*NB +: NB];
      nxt[(p*120+111)*NB +: NB] = state[(p*120+28)*NB +: NB];
      nxt[(p*120+92)*NB +: NB] = state[(p*120+29)*NB +: NB];
      nxt[(p*120+90)*NB +: NB] = state[(p*120+30)*NB +: NB];
      nxt[(p*120+108)*NB +: NB] = state[(p*120+31)*NB +: NB];
      nxt[(p*120+107)*NB +: NB] = state[(p*120+32)*NB +: NB];
      nxt[(p*120+74)*NB +: NB] = state[(p*120+33)*NB +: NB];
      nxt[(p*120+42)*NB +: NB] = state[(p*120+34)*NB +: NB];
      nxt[(p*120+69)*NB +: NB] = state[(p*120+35)*NB +: NB];
      nxt[(p*120+67)*NB +: NB] = state[(p*120+36)*NB +: NB];
      nxt[(p*120+103)*NB +: NB] = state[(p*120+37)*NB +: NB];
      nxt[(p*120+101)*NB +: NB] = state[(p*120+38)*NB +: NB];
      nxt[(((p+95)%NP)*120+57)*NB +: NB] = state[(p*120+39)*NB +: NB];
      nxt[(((p+95)%NP)*120+55)*NB +: NB] = state[(p*120+40)*NB +: NB];
      nxt[(p*120+94)*NB +: NB] = state[(p*120+41)*NB +: NB];
      nxt[(p*120+93)*NB +: NB] = state[(p*120+42)*NB +: NB];
      nxt[(p*120+109)*NB +: NB] = state[(p*120+43)*NB +: NB];
      nxt[(p*120+88)*NB +: NB] = state[(p*120+44)*NB +: NB];
      nxt[(((p+95)%NP)*120+32)*NB +: NB] = state[(p*120+45)*NB +: NB];
      nxt[(p*120+44)*NB +: NB] = state[(p*120+46)*NB +: NB];
      nxt[(p*120+43)*NB +: NB] = state[(p*120+47)*NB +: NB];
      nxt[(p*120+30)*NB +: NB] = state[(p*120+48)*NB +: NB];
      nxt[(p*120+28)*NB +: NB] = state[(p*120+49)*NB +: NB];
      nxt[(p*120+72)*NB +: NB] = state[(p*120+50)*NB +: NB];
      nxt[(p*120+70)*NB +: NB] = state[(p*120+51)*NB +: NB];
      nxt[(p*120+24)*NB +: NB] = state[(p*120+52)*NB +: NB];
      nxt[(p*120+22)*NB +: NB] = state[(p*120+53)*NB +: NB];
      nxt[(p*120+68)*NB +: NB] = state[(p*120+54)*NB +: NB];
      nxt[(p*120+66)*NB +: NB] = state[(p*120+55)*NB +: NB];
      nxt[(p*120+40)*NB +: NB] = state[(p*120+56)*NB +: NB];
      nxt[(p*120+38)*NB +: NB] = state[(p*120+57)*NB +: NB];
      nxt[(p*120+83)*NB +: NB] = state[(p*120+58)*NB +: NB];
      nxt[(((p+95)%NP)*120+61)*NB +: NB] = state[(p*120+59)*NB +: NB];
      nxt[(((p+95)%NP)*120+58)*NB +: NB] = state[(p*120+60)*NB +: NB];
      nxt[(p*120+36)*NB +: NB] = state[(p*120+61)*NB +: NB];
      nxt[(p*120+81)*NB +: NB] = state[(p*120+62)*NB +: NB];
      nxt[(p*120+79)*NB +: NB] = state[(p*120+63)*NB +: NB];
      nxt[(p*120+53)*NB +: NB] = state[(p*120+64)*NB +: NB];
      nxt[(p*120+51)*NB +: NB] = state[(p*120+65)*NB +: NB];
      nxt[(p*120+97)*NB +: NB] = state[(p*120+66)*NB +: NB];
      nxt[(p*120+95)*NB +: NB] = state[(p*120+67)*NB +: NB];
      nxt[(p*120+49)*NB +: NB] = state[(p*120+68)*NB +: NB];
      nxt[(p*120+47)*NB +: NB] = state[(p*120+69)*NB +: NB];
      nxt[(p*120+91)*NB +: NB] = state[(p*120+70)*NB +: NB];
      nxt[(p*120+89)*NB +: NB] = state[(p*120+71)*NB +: NB];
      nxt[(p*120+76)*NB +: NB] = state[(p*120+72)*NB +: NB];
      nxt[(p*120+75)*NB +: NB] = state[(p*120+73)*NB +: NB];
      nxt[(((p+95)%NP)*120+87)*NB +: NB] = state[(p*120+74)*NB +: NB];
      nxt[(p*120+31)*NB +: NB] = state[(p*120+75)*NB +: NB];
      nxt[(p*120+10)*NB +: NB] = state[(p*120+76)*NB +: NB];
      nxt[(p*120+26)*NB +: NB] = state[(p*120+77)*NB +: NB];
      nxt[(p*120+25)*NB +: NB] = state[(p*120+78)*NB +: NB];
      nxt[(((p+95)%NP)*120+64)*NB +: NB] = state[(p*120+79)*NB +: NB];
      nxt[(((p+95)%NP)*120+62)*NB +: NB] = state[(p*120+80)*NB +: NB];
      nxt[(p*120+18)*NB +: NB] = state[(p*120+81)*NB +: NB];
      nxt[(p*120+16)*NB +: NB] = state[(p*120+82)*NB +: NB];
      nxt[(p*120+52)*NB +: NB] = state[(p*120+83)*NB +: NB];
      nxt[(p*120+50)*NB +: NB] = state[(p*120+84)*NB +: NB];
      nxt[(p*120+77)*NB +: NB] = state[(p*120+85)*NB +: NB];
      nxt[(p*120+45)*NB +: NB] = state[(p*120+86)*NB +: NB];
      nxt[(p*120+12)*NB +: NB] = state[(p*120+87)*NB +: NB];
      nxt[(p*120+11)*NB +: NB] = state[(p*120+88)*NB +: NB];
      nxt[(p*120+29)*NB +: NB] = state[(p*120+89)*NB +: NB];
      nxt[(p*120+27)*NB +: NB] = state[(p*120+90)*NB +: NB];
      nxt[(p*120+8)*NB +: NB] = state[(p*120+91)*NB +: NB];
      nxt[(p*120+6)*NB +: NB] = state[(p*120+92)*NB +: NB];
      nxt[(p*120+41)*NB +: NB] = state[(p*120+93)*NB +: NB];
      nxt[(p*120+4)*NB +: NB] = state[(p*120+94)*NB +: NB];
      nxt[(p*120+39)*NB +: NB] = state[(p*120+95)*NB +: NB];
      nxt[(p*120+37)*NB +: NB] = state[(p*120+96)*NB +: NB];
      nxt[(p*120+20)*NB +: NB] = state[(p*120+97)*NB +: NB];
      nxt[(p*120+19)*NB +: NB] = state[(p*120+98)*NB +: NB];
      nxt[(p*120+59)*NB +: NB] = state[(p*120+99)*NB +: NB];
      nxt[(p*120+14)*NB +: NB] = state[(p*120+100)*NB +: NB];
      nxt[(p*120+56)*NB +: NB] = state[(p*120+101)*NB +: NB];
      nxt[(p*120+54)*NB +: NB] = state[(p*120+102)*NB +: NB];
      nxt[(p*120+34)*NB +: NB] = state[(p*120+103)*NB +: NB];
      nxt[(p*120+33)*NB +: NB] = state[(p*120+104)*NB +: NB];
      nxt[(p*120+48)*NB +: NB] = state[(p*120+105)*NB +: NB];
      nxt[(p*120+46)*NB +: NB] = state[(p*120+106)*NB +: NB];
      nxt[(p*120+9)*NB +: NB] = state[(p*120+107)*NB +: NB];
      nxt[(((p+95)%NP)*120+0)*NB +: NB] = state[(p*120+108)*NB +: NB];
      nxt[(p*120+7)*NB +: NB] = state[(p*120+109)*NB +: NB];
      nxt[(p*120+5)*NB +: NB] = state[(p*120+110)*NB +: NB];
      nxt[(p*120+23)*NB +: NB] = state[(p*120+111)*NB +: NB];
      nxt[(p*120+21)*NB +: NB] = state[(p*120+112)*NB +: NB];
      nxt[(p*120+2)*NB +: NB] = state[(p*120+113)*NB +: NB];
      nxt[(p*120+1)*NB +: NB] = state[(p*120+114)*NB +: NB];
      nxt[(p*120+17)*NB +: NB] = state[(p*120+115)*NB +: NB];
      nxt[(p*120+15)*NB +: NB] = state[(p*120+116)*NB +: NB];
      nxt[(p*120+35)*NB +: NB] = state[(p*120+117)*NB +: NB];
      nxt[(((p+95)%NP)*120+13)*NB +: NB] = state[(p*120+118)*NB +: NB];
      nxt[(p*120+3)*NB +: NB] = state[(p*120+119)*NB +: NB];
    end
    if (inj_en[0]) nxt[(0*120+0)*NB +: NB] = inj_val[0*NB +: NB];
    if (inj_en[1]) nxt[(0*120+2)*NB +: NB] = inj_val[1*NB +: NB];
    if (inj_en[2]) nxt[(0*120+4)*NB +: NB] = inj_val[2*NB +: NB];
    if (inj_en[3]) nxt[(0*120+18)*NB +: NB] = inj_val[3*NB +: NB];
  end

  always_ff @(posedge clk) if (enable) state <= nxt;

  genvar p;
  generate for (p=0;p<NP;p++) begin : tg
    assign tap[(p*8+0)*NB +: NB] = state[(p*120+45)*NB +: NB];
    assign tap[(p*8+1)*NB +: NB] = state[(p*120+74)*NB +: NB];
    assign tap[(p*8+2)*NB +: NB] = state[(p*120+47)*NB +: NB];
    assign tap[(p*8+3)*NB +: NB] = state[(p*120+72)*NB +: NB];
    assign tap[(p*8+4)*NB +: NB] = state[(p*120+49)*NB +: NB];
    assign tap[(p*8+5)*NB +: NB] = state[(p*120+70)*NB +: NB];
    assign tap[(p*8+6)*NB +: NB] = state[(p*120+52)*NB +: NB];
    assign tap[(p*8+7)*NB +: NB] = state[(p*120+67)*NB +: NB];
  end endgenerate
  assign state_o = state;
endmodule
`default_nettype wire
