// GENERATED: seam-crossing COUPLED N-plate permutation. One permutation over NP*120 nodes;
// at the service-fiber nodes the tick routes to the NEXT plate (ring seam), else stays in-plate.
module scaled_perm_coupled #(parameter int NP=6, parameter int NB=7) (
    input logic clk, input logic rst, input logic load, input logic enable,
    input logic [120*NB-1:0] seed, output logic [NB-1:0] probe);
  localparam int N=NP*120;
  logic [N*NB-1:0] sq, ns;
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
  // distinct per-plate load seed so plates don't collapse
  logic [N*NB-1:0] sload;
  generate for (gp=0;gp<NP;gp=gp+1) for (gn=0;gn<120;gn=gn+1)
    assign sload[(gp*120+gn)*NB +: NB] = seed[gn*NB +: NB] ^ (gp[NB-1:0]+gn[NB-1:0]);
  endgenerate
  always_ff @(posedge clk) sq <= rst?'0:(load?sload:(enable?ns:sq));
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
