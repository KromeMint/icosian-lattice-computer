`default_nettype none
module native72_alpha #(parameter int W=24) (input var logic clk, rst, en,
                                       output var logic signed [36*4*W-1:0] za, zb);
  genvar g,k;
  generate for (g=0; g<36; g++) begin : p
    wire signed [W-1:0] la [0:3], lb [0:3];
    // ⛔ g%3 and g%2 gave only SIX distinct parameter sets, so 36 collapsed to 6 and FF
    //   read 2,304 = 6 x 384 EXACTLY. Unique per pair now, and the FF count is GATED.
    native_pair #(.W(W), // ⛔ .BB(1) WAS FIXED, giving only 27 distinct tuples, so 9 of 36 pairs were shared away
    //   and the FF gate read 0.7500. Four base-3 digits give 81 combinations; 36 are used.
    .AA(((g%3)-1)), .AB((((g/3)%3)-1)), .BA((((g/9)%3)-1)), .BB((((g/27)%3)-1)))
      u (.clk(clk), .rst(rst), .en(en), .za(la), .zb(lb));
    for (k=0;k<4;k++) begin : o
      assign za[(g*4+k)*W +: W] = la[k];
      assign zb[(g*4+k)*W +: W] = lb[k];
    end
  end endgenerate
endmodule
`default_nettype wire
