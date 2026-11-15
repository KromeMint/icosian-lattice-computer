// GENERATED: seam-crossing COUPLED N-plate permutation. One permutation over NP*120 nodes;
// at the service-fiber nodes the tick routes to the NEXT plate (ring seam), else stays in-plate.
// ⚑ VARIANT 012045Z: NO LOAD PORT. Identical permutation and identical seam; the only
//   change is that the state is INITIALISED AT CONFIGURATION (FF INIT) instead of being
//   multiplexed in. The CO spotted it from the numbers: the as-built 216 spent
//   179,930 LUT3 on one 2:1 mux per state bit, for a load used in a single cycle, while
//   THE TICK ITSELF IS PURE ROUTING AND COSTS ZERO LUT.
module scaled_perm_coupled_init #(parameter int NP=6, parameter int NB=7, parameter int CID=0) (
    input logic clk, input logic enable, output logic [NB-1:0] probe);
  localparam int N=NP*120;
  logic [N*NB-1:0] sq; logic [N*NB-1:0] ns;
  integer p; genvar gp,gn;
  always_comb begin
    ns='0;
    for (p=0;p<NP;p=p+1) begin
      ns[(((p+1)%NP)*120+108)*NB +: NB] = sq[(p*120+0)*NB +: NB]; // seam -> next plate
      ns[(p*120+114)*NB +: NB] = sq[(p*120+1)*NB +: NB];
      ns[(p*120+113)*NB +: NB] = sq[(p*120+2)*NB +: NB];
      ns[(p*120+119)*NB +: NB] = sq[(p*120+3)*NB +: NB];
      ns[(p*120+94)*NB +: NB] = sq[(p*120+4)*NB +: NB];
      ns[(p*120+110)*NB +: NB] = sq[(p*120+5)*NB +: NB];
      ns[(p*120+92)*NB +: NB] = sq[(p*120+6)*NB +: NB];
      ns[(p*120+109)*NB +: NB] = sq[(p*120+7)*NB +: NB];
      ns[(p*120+91)*NB +: NB] = sq[(p*120+8)*NB +: NB];
      ns[(p*120+107)*NB +: NB] = sq[(p*120+9)*NB +: NB];
      ns[(p*120+76)*NB +: NB] = sq[(p*120+10)*NB +: NB];
      ns[(p*120+88)*NB +: NB] = sq[(p*120+11)*NB +: NB];
      ns[(p*120+87)*NB +: NB] = sq[(p*120+12)*NB +: NB];
      ns[(((p+1)%NP)*120+118)*NB +: NB] = sq[(p*120+13)*NB +: NB]; // seam -> next plate
      ns[(p*120+100)*NB +: NB] = sq[(p*120+14)*NB +: NB];
      ns[(p*120+116)*NB +: NB] = sq[(p*120+15)*NB +: NB];
      ns[(p*120+82)*NB +: NB] = sq[(p*120+16)*NB +: NB];
      ns[(p*120+115)*NB +: NB] = sq[(p*120+17)*NB +: NB];
      ns[(p*120+81)*NB +: NB] = sq[(p*120+18)*NB +: NB];
      ns[(p*120+98)*NB +: NB] = sq[(p*120+19)*NB +: NB];
      ns[(p*120+97)*NB +: NB] = sq[(p*120+20)*NB +: NB];
      ns[(p*120+112)*NB +: NB] = sq[(p*120+21)*NB +: NB];
      ns[(p*120+53)*NB +: NB] = sq[(p*120+22)*NB +: NB];
      ns[(p*120+111)*NB +: NB] = sq[(p*120+23)*NB +: NB];
      ns[(p*120+52)*NB +: NB] = sq[(p*120+24)*NB +: NB];
      ns[(p*120+78)*NB +: NB] = sq[(p*120+25)*NB +: NB];
      ns[(p*120+77)*NB +: NB] = sq[(p*120+26)*NB +: NB];
      ns[(p*120+90)*NB +: NB] = sq[(p*120+27)*NB +: NB];
      ns[(p*120+49)*NB +: NB] = sq[(p*120+28)*NB +: NB];
      ns[(p*120+89)*NB +: NB] = sq[(p*120+29)*NB +: NB];
      ns[(p*120+48)*NB +: NB] = sq[(p*120+30)*NB +: NB];
      ns[(p*120+75)*NB +: NB] = sq[(p*120+31)*NB +: NB];
      ns[(((p+1)%NP)*120+45)*NB +: NB] = sq[(p*120+32)*NB +: NB]; // seam -> next plate
      ns[(p*120+104)*NB +: NB] = sq[(p*120+33)*NB +: NB];
      ns[(p*120+103)*NB +: NB] = sq[(p*120+34)*NB +: NB];
      ns[(p*120+117)*NB +: NB] = sq[(p*120+35)*NB +: NB];
      ns[(p*120+61)*NB +: NB] = sq[(p*120+36)*NB +: NB];
      ns[(p*120+96)*NB +: NB] = sq[(p*120+37)*NB +: NB];
      ns[(p*120+57)*NB +: NB] = sq[(p*120+38)*NB +: NB];
      ns[(p*120+95)*NB +: NB] = sq[(p*120+39)*NB +: NB];
      ns[(p*120+56)*NB +: NB] = sq[(p*120+40)*NB +: NB];
      ns[(p*120+93)*NB +: NB] = sq[(p*120+41)*NB +: NB];
      ns[(p*120+34)*NB +: NB] = sq[(p*120+42)*NB +: NB];
      ns[(p*120+47)*NB +: NB] = sq[(p*120+43)*NB +: NB];
      ns[(p*120+46)*NB +: NB] = sq[(p*120+44)*NB +: NB];
      ns[(p*120+86)*NB +: NB] = sq[(p*120+45)*NB +: NB];
      ns[(p*120+106)*NB +: NB] = sq[(p*120+46)*NB +: NB];
      ns[(p*120+69)*NB +: NB] = sq[(p*120+47)*NB +: NB];
      ns[(p*120+105)*NB +: NB] = sq[(p*120+48)*NB +: NB];
      ns[(p*120+68)*NB +: NB] = sq[(p*120+49)*NB +: NB];
      ns[(p*120+84)*NB +: NB] = sq[(p*120+50)*NB +: NB];
      ns[(p*120+65)*NB +: NB] = sq[(p*120+51)*NB +: NB];
      ns[(p*120+83)*NB +: NB] = sq[(p*120+52)*NB +: NB];
      ns[(p*120+64)*NB +: NB] = sq[(p*120+53)*NB +: NB];
      ns[(p*120+102)*NB +: NB] = sq[(p*120+54)*NB +: NB];
      ns[(((p+1)%NP)*120+40)*NB +: NB] = sq[(p*120+55)*NB +: NB]; // seam -> next plate
      ns[(p*120+101)*NB +: NB] = sq[(p*120+56)*NB +: NB];
      ns[(((p+1)%NP)*120+39)*NB +: NB] = sq[(p*120+57)*NB +: NB]; // seam -> next plate
      ns[(((p+1)%NP)*120+60)*NB +: NB] = sq[(p*120+58)*NB +: NB]; // seam -> next plate
      ns[(p*120+99)*NB +: NB] = sq[(p*120+59)*NB +: NB];
      ns[(p*120+20)*NB +: NB] = sq[(p*120+60)*NB +: NB];
      ns[(((p+1)%NP)*120+59)*NB +: NB] = sq[(p*120+61)*NB +: NB]; // seam -> next plate
      ns[(((p+1)%NP)*120+80)*NB +: NB] = sq[(p*120+62)*NB +: NB]; // seam -> next plate
      ns[(p*120+18)*NB +: NB] = sq[(p*120+63)*NB +: NB];
      ns[(((p+1)%NP)*120+79)*NB +: NB] = sq[(p*120+64)*NB +: NB]; // seam -> next plate
      ns[(p*120+17)*NB +: NB] = sq[(p*120+65)*NB +: NB];
      ns[(p*120+55)*NB +: NB] = sq[(p*120+66)*NB +: NB];
      ns[(p*120+36)*NB +: NB] = sq[(p*120+67)*NB +: NB];
      ns[(p*120+54)*NB +: NB] = sq[(p*120+68)*NB +: NB];
      ns[(p*120+35)*NB +: NB] = sq[(p*120+69)*NB +: NB];
      ns[(p*120+51)*NB +: NB] = sq[(p*120+70)*NB +: NB];
      ns[(p*120+14)*NB +: NB] = sq[(p*120+71)*NB +: NB];
      ns[(p*120+50)*NB +: NB] = sq[(p*120+72)*NB +: NB];
      ns[(p*120+13)*NB +: NB] = sq[(p*120+73)*NB +: NB];
      ns[(p*120+33)*NB +: NB] = sq[(p*120+74)*NB +: NB];
      ns[(p*120+73)*NB +: NB] = sq[(p*120+75)*NB +: NB];
      ns[(p*120+72)*NB +: NB] = sq[(p*120+76)*NB +: NB];
      ns[(p*120+85)*NB +: NB] = sq[(p*120+77)*NB +: NB];
      ns[(p*120+26)*NB +: NB] = sq[(p*120+78)*NB +: NB];
      ns[(p*120+63)*NB +: NB] = sq[(p*120+79)*NB +: NB];
      ns[(p*120+24)*NB +: NB] = sq[(p*120+80)*NB +: NB];
      ns[(p*120+62)*NB +: NB] = sq[(p*120+81)*NB +: NB];
      ns[(p*120+23)*NB +: NB] = sq[(p*120+82)*NB +: NB];
      ns[(p*120+58)*NB +: NB] = sq[(p*120+83)*NB +: NB];
      ns[(p*120+2)*NB +: NB] = sq[(p*120+84)*NB +: NB];
      ns[(p*120+16)*NB +: NB] = sq[(p*120+85)*NB +: NB];
      ns[(p*120+15)*NB +: NB] = sq[(p*120+86)*NB +: NB];
      ns[(((p+1)%NP)*120+74)*NB +: NB] = sq[(p*120+87)*NB +: NB]; // seam -> next plate
      ns[(p*120+44)*NB +: NB] = sq[(p*120+88)*NB +: NB];
      ns[(p*120+71)*NB +: NB] = sq[(p*120+89)*NB +: NB];
      ns[(p*120+30)*NB +: NB] = sq[(p*120+90)*NB +: NB];
      ns[(p*120+70)*NB +: NB] = sq[(p*120+91)*NB +: NB];
      ns[(p*120+29)*NB +: NB] = sq[(p*120+92)*NB +: NB];
      ns[(p*120+42)*NB +: NB] = sq[(p*120+93)*NB +: NB];
      ns[(p*120+41)*NB +: NB] = sq[(p*120+94)*NB +: NB];
      ns[(p*120+67)*NB +: NB] = sq[(p*120+95)*NB +: NB];
      ns[(p*120+8)*NB +: NB] = sq[(p*120+96)*NB +: NB];
      ns[(p*120+66)*NB +: NB] = sq[(p*120+97)*NB +: NB];
      ns[(p*120+7)*NB +: NB] = sq[(p*120+98)*NB +: NB];
      ns[(p*120+22)*NB +: NB] = sq[(p*120+99)*NB +: NB];
      ns[(p*120+21)*NB +: NB] = sq[(p*120+100)*NB +: NB];
      ns[(p*120+38)*NB +: NB] = sq[(p*120+101)*NB +: NB];
      ns[(p*120+4)*NB +: NB] = sq[(p*120+102)*NB +: NB];
      ns[(p*120+37)*NB +: NB] = sq[(p*120+103)*NB +: NB];
      ns[(p*120+3)*NB +: NB] = sq[(p*120+104)*NB +: NB];
      ns[(p*120+19)*NB +: NB] = sq[(p*120+105)*NB +: NB];
      ns[(((p+1)%NP)*120+1)*NB +: NB] = sq[(p*120+106)*NB +: NB]; // seam -> next plate
      ns[(p*120+32)*NB +: NB] = sq[(p*120+107)*NB +: NB];
      ns[(p*120+31)*NB +: NB] = sq[(p*120+108)*NB +: NB];
      ns[(p*120+43)*NB +: NB] = sq[(p*120+109)*NB +: NB];
      ns[(p*120+12)*NB +: NB] = sq[(p*120+110)*NB +: NB];
      ns[(p*120+28)*NB +: NB] = sq[(p*120+111)*NB +: NB];
      ns[(p*120+10)*NB +: NB] = sq[(p*120+112)*NB +: NB];
      ns[(p*120+27)*NB +: NB] = sq[(p*120+113)*NB +: NB];
      ns[(p*120+9)*NB +: NB] = sq[(p*120+114)*NB +: NB];
      ns[(p*120+25)*NB +: NB] = sq[(p*120+115)*NB +: NB];
      ns[(p*120+0)*NB +: NB] = sq[(p*120+116)*NB +: NB];
      ns[(p*120+6)*NB +: NB] = sq[(p*120+117)*NB +: NB];
      ns[(p*120+5)*NB +: NB] = sq[(p*120+118)*NB +: NB];
      ns[(((p+1)%NP)*120+11)*NB +: NB] = sq[(p*120+119)*NB +: NB]; // seam -> next plate
    end
  end
  // the seed as an INITIAL VALUE -> FF INIT attributes, zero fabric cost.
  // distinct per (cell, plate, node) so nothing can be merged by synthesis.
  initial begin
    for (int ip=0; ip<NP; ip++)
      for (int jn=0; jn<120; jn++)
        // ⛔ was: (CID ^ ip ^ jn) | 7'h01  -- THREE indices XORed into 7 bits collide
        //   constantly; ~94 of 216 plates survived distinct and the FF count exposed it
        //   (78,522 against 181,440). FOURTH instance of this fault today. The plate id
        //   0..215 needs 8 bits, so it is carried across TWO node slots and cannot truncate.
        sq[(ip*120+jn)*NB +: NB] =
            (jn == 0) ? ((CID*6 + ip) % 128) :
            (jn == 1) ? ((CID*6 + ip) / 128) :
                        // ⛔ was: jn | 7'h01 -- pinning bit 0 high on 118 of 120 slots let
                        //   Vivado prove most of bit-plane 0 constant and trim it (FF came
                        //   in at 162,451 of 181,440 = 0.895). Use a pattern where EVERY
                        //   bit varies across slots and nothing is provably constant.
                        (((jn * 37) + 11) % 128);
  end
  always_ff @(posedge clk) if (enable) sq <= ns;
  // staged per-plate local readout
  logic [NB-1:0] pstat [0:NP-1];
  generate for (gp=0;gp<NP;gp=gp+1) begin: rd
    logic [NB-1:0] a; integer k;
    always_comb begin a='0; for(k=0;k<120;k=k+1) a=a^sq[(gp*120+k)*NB +: NB]; end
    logic [NB-1:0] r; always_ff @(posedge clk) r<=a; assign pstat[gp]=r;
  end endgenerate
  integer j; logic [NB-1:0] acc;
  always_comb begin acc='0; for(j=0;j<NP;j=j+1) acc=acc^pstat[j]; end
  logic [NB-1:0] pq; always_ff @(posedge clk) pq<=acc; assign probe=pq;
endmodule
