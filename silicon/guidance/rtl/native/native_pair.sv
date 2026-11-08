// native_pair.sv -- THE NATIVE UP/DOWN PAIR STATE EVALUATOR, Z[phi] end to end.
//   up arm   : q <- C(q)      = g5 q g6          -- adds and wires
//   down arm : p <- C^-1(p)   = g5bar p g6bar    -- SAME structure, conjugated literals
//   output   : A*up + B*down, with A,B as Z[phi] LITERAL pairs -> golden_mul_cp -> adds
// NO trig. NO CORDIC. NO divider. NO Kepler solve. NO binary fixed-point scaling: the radial
// axis is the phi-EXPONENT and is carried outside this datapath as an integer.
// ⛔ A,B ARE ELABORATION LITERALS HERE. If they must vary at runtime this module gains real
//   multipliers and the comparison changes. Stated, not hidden.
`default_nettype none
module native_pair #(parameter int W=24, parameter int AA=1, parameter int AB=0,
                                         parameter int BA=0, parameter int BB=0) (
    input  var logic clk, rst, en,
    output var logic signed [W-1:0] za [0:3], zb [0:3]);
  logic signed [W-1:0] ua [0:3], ub [0:3], da [0:3], db [0:3];
  wire  signed [W-1:0] una[0:3], unb[0:3], dna[0:3], dnb[0:3];
  native_tick #(.W(W), .INV(0)) u_up (.xa(ua), .xb(ub), .ya(una), .yb(unb));
  native_tick #(.W(W), .INV(1)) u_dn (.xa(da), .xb(db), .ya(dna), .yb(dnb));
  always_ff @(posedge clk) begin
    if (rst) begin
      for (int k=0;k<4;k++) begin
        ua[k] <= (k==0) ? W'(2) : '0;  ub[k] <= '0;    // the identity, limbs (2,0)
        da[k] <= (k==0) ? W'(2) : '0;  db[k] <= '0;
      end
    end else if (en) begin
      for (int k=0;k<4;k++) begin
        ua[k] <= una[k]; ub[k] <= unb[k];
        da[k] <= dna[k]; db[k] <= dnb[k];
      end
    end
  end
  // z = A*up + B*down, both amplitudes LITERAL golden pairs -> adds
  // ⛔⛔ THE AMPLITUDES ARE WHERE THE COST IS, AND THE FIRST RUN PROVED IT: with AA=g+1 etc.
  //   (arbitrary integers up to 36) this synthesised 708 DSP. golden_mul_cp is free ONLY when
  //   CA,CB are in {0,+-1} -- the icosahedral alphabet. 36 DISTINCT orbits need 36 distinct
  //   amplitude pairs, which CANNOT all be alphabet values, so the amplitude multiply is a
  //   REAL cost. use_dsp="no" forces it into shifts and adds so the native cost is measured
  //   rather than hidden in a hard macro.
  (* use_dsp = "no" *) wire signed [W-1:0] Aa[0:3], Ab[0:3], Ba[0:3], Bb[0:3];
  genvar k;
  generate for (k=0;k<4;k++) begin : amp
    golden_mul_cp #(.W(W), .CA(AA), .CB(AB)) uA (.x(ua[k]), .y(ub[k]), .ya(Aa[k]), .yb(Ab[k]), .ovf());
    golden_mul_cp #(.W(W), .CA(BA), .CB(BB)) uB (.x(da[k]), .y(db[k]), .ya(Ba[k]), .yb(Bb[k]), .ovf());
    assign za[k] = Aa[k] + Ba[k];
    assign zb[k] = Ab[k] + Bb[k];
  end endgenerate
endmodule
// ⛔⛔ THE FIRST VERSION OF THIS MODULE GAVE ALL 36 PAIRS IDENTICAL PARAMETERS AND NO INPUT,
//   SO SYNTHESIS COLLAPSED THEM INTO ONE. It reported 5,032 LUT with FF = 384, and 384 is
//   EXACTLY 4 components x 2 limbs x 24 bits x 2 arms = ONE PAIR. "FF far below projection ==
//   PRUNING" is a logged rule and I nearly reported one pair as the cost of seventy-two.
//   ⇒ Each pair now carries DISTINCT amplitude literals -- 36 different orbits, which is the
//     realistic case -- so none of them can be shared away.
module native72 #(parameter int W=24) (input var logic clk, rst, en,
                                       output var logic signed [36*4*W-1:0] za, zb);
  genvar g,k;
  generate for (g=0; g<36; g++) begin : p
    wire signed [W-1:0] la [0:3], lb [0:3];
    // ⛔ g%3 and g%2 gave only SIX distinct parameter sets, so 36 collapsed to 6 and FF
    //   read 2,304 = 6 x 384 EXACTLY. Unique per pair now, and the FF count is GATED.
    native_pair #(.W(W), .AA(g+1), .AB(g), .BA(36-g), .BB(g+2))
      u (.clk(clk), .rst(rst), .en(en), .za(la), .zb(lb));
    for (k=0;k<4;k++) begin : o
      assign za[(g*4+k)*W +: W] = la[k];
      assign zb[(g*4+k)*W +: W] = lb[k];
    end
  end endgenerate
endmodule
`default_nettype wire
