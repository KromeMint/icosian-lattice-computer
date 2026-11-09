`default_nettype none
module tb_zinv3;
  localparam int WM=18, WF=16, WE=10;
  logic signed [WM-1:0] man; logic signed [WE-1:0] e2;
  logic signed [2*WM-1:0] iv, ivb; logic signed [WE-1:0] ie, ieb; logic od, odb;
  zinv3     #(.WM(WM),.WF(WF),.WE(WE)) dut (.man(man),.e2(e2),.inv_man(iv),.inv_e(ie),.e_odd(od));
  zinv3_bad #(.WM(WM),.WF(WF),.WE(WE)) bad (.man(man),.e2(e2),.inv_man(ivb),.inv_e(ieb),.e_odd(odb));
  localparam longint MV [0:63] = '{64'sd65536, 64'sd66179, 64'sd66822, 64'sd67465, 64'sd68108, 64'sd68751, 64'sd69393, 64'sd70036, 64'sd70679, 64'sd71322, 64'sd71965, 64'sd72608, 64'sd73251, 64'sd73894, 64'sd74537, 64'sd75180, 64'sd75823, 64'sd76466, 64'sd77108, 64'sd77751, 64'sd78394, 64'sd79037, 64'sd79680, 64'sd80323, 64'sd80966, 64'sd81609, 64'sd82252, 64'sd82895, 64'sd83538, 64'sd84180, 64'sd84823, 64'sd85466, 64'sd86109, 64'sd86752, 64'sd87395, 64'sd88038, 64'sd88681, 64'sd89324, 64'sd89967, 64'sd90610, 64'sd91252, 64'sd91895, 64'sd92538, 64'sd93181, 64'sd93824, 64'sd94467, 64'sd95110, 64'sd95753, 64'sd96396, 64'sd97039, 64'sd97682, 64'sd98325, 64'sd98967, 64'sd99610, 64'sd100253, 64'sd100896, 64'sd101539, 64'sd102182, 64'sd102825, 64'sd103468, 64'sd104111, 64'sd104754, 64'sd105397, 64'sd106039};
  localparam longint HV [0:63] = '{64'sd65521, 64'sd63634, 64'sd61819, 64'sd60072, 64'sd58388, 64'sd56766, 64'sd55206, 64'sd53699, 64'sd52244, 64'sd50842, 64'sd49491, 64'sd48185, 64'sd46926, 64'sd45712, 64'sd44537, 64'sd43404, 64'sd42310, 64'sd41249, 64'sd40228, 64'sd39239, 64'sd38282, 64'sd37355, 64'sd36459, 64'sd35593, 64'sd34748, 64'sd33933, 64'sd33146, 64'sd32382, 64'sd31640, 64'sd30922, 64'sd30224, 64'sd29547, 64'sd28887, 64'sd28248, 64'sd27630, 64'sd27029, 64'sd26446, 64'sd25878, 64'sd25327, 64'sd24788, 64'sd24268, 64'sd23759, 64'sd23267, 64'sd22788, 64'sd22323, 64'sd21871, 64'sd21431, 64'sd21000, 64'sd20579, 64'sd20176, 64'sd19777, 64'sd19393, 64'sd19020, 64'sd18656, 64'sd18301, 64'sd17948, 64'sd17610, 64'sd17282, 64'sd16961, 64'sd16645, 64'sd16337, 64'sd16037, 64'sd15743, 64'sd15447};
  int nb=0,nbf=0,ne=0;
  initial begin
    for (int t=0;t<64;t++) begin
      man=WM'(MV[t]); e2=WE'(2*(t%7)); #1;
      if (iv !== (2*WM)'(HV[t])) begin nb++; if(nb<4) $display("  MISMATCH t=%0d got %0d want %0d",t,iv,HV[t]); end
      if (ivb !== (2*WM)'(HV[t])) nbf++;
      if (ie !== WE'(-3*((2*(t%7))>>>1))) ne++;
      if (od !== 1'b0) ne++;
    end
    $display("");
    $display("  mantissa comparisons  : 64");
    $display("  RTL vs host mismatches: %0d", nb);
    $display("  PLANTED FAULT         : %0d  (must be > 0)", nbf);
    $display("  exponent-path errors  : %0d", ne);
    if (nb==0 && nbf>0 && ne==0) $display("=== PASS  NO DIVIDE: exponent path exact, mantissa bit-exact");
    else $display("=== FAIL  nb=%0d nbf=%0d ne=%0d", nb,nbf,ne);
    $finish;
  end
endmodule
`default_nettype wire
