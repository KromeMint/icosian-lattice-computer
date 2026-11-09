// zrad3.sv -- GENERATED. |z|^-3 FROM THE PAIR FORM. NOTHING FITTED.
//   z = A.C^k + B.C^-k - e  =>  |z| = 1 - e cos E  EXACTLY (no sqrt, measured 2.22e-16)
//   x := 1 - |z| = e cos E  -- ONE SUBTRACT upstream, |x| <= e.
//   |z|^-3 = (1-x)^-3 = SUM C(n+2,2) x^n   TRIANGULAR numbers from a TWO-TERM
//   recurrence t_n = t_(n-1) + (n+1). Coefficients 1,3,6,...,91 -- max 7 BITS.
//
//   ⛔⛔ THE PRODUCT NEEDS ITS OWN WIDTH. The FIRST version of this file wrote
//      $signed(p)*$signed(x) in a self-determined 28-bit context, so the product
//      OVERFLOWED BEFORE THE >>> S. Every term vanished, acc == p0, and the TB read
//      220/220 mismatches. gen_zinv3.py carries the SAME warning and I reproduced
//      the bug anyway. Products are now built in 84 bits explicitly.
`default_nettype none
module zrad3 #(parameter int W = 28, parameter int S = 24) (
    input  var logic signed [W-1:0] x,
    output var logic signed [W-1:0] inv3
);
  logic signed [27:0] p0;
  logic signed [27:0] p1;
  logic signed [26:0] p2;
  logic signed [24:0] p3;
  logic signed [22:0] p4;
  logic signed [20:0] p5;
  logic signed [19:0] p6;
  logic signed [17:0] p7;
  logic signed [15:0] p8;
  logic signed [13:0] p9;
  logic signed [11:0] p10;
  logic signed [9:0] p11;
  logic signed [9:0] p12;
  logic signed [83:0] pr1;
  logic signed [83:0] pr2;
  logic signed [83:0] pr3;
  logic signed [83:0] pr4;
  logic signed [83:0] pr5;
  logic signed [83:0] pr6;
  logic signed [83:0] pr7;
  logic signed [83:0] pr8;
  logic signed [83:0] pr9;
  logic signed [83:0] pr10;
  logic signed [83:0] pr11;
  logic signed [83:0] pr12;
  logic signed [83:0] cm1;
  logic signed [83:0] cm2;
  logic signed [83:0] cm3;
  logic signed [83:0] cm4;
  logic signed [83:0] cm5;
  logic signed [83:0] cm6;
  logic signed [83:0] cm7;
  logic signed [83:0] cm8;
  logic signed [83:0] cm9;
  logic signed [83:0] cm10;
  logic signed [83:0] cm11;
  logic signed [83:0] cm12;
  logic signed [27:0] acc [0:12];
  always_comb begin
    p0 = 28'sd1 <<< S;
    pr1 = (84)'($signed(p0)) * (84)'($signed(x));
    p1  = 28'(pr1 >>> S);
    pr2 = (84)'($signed(p1)) * (84)'($signed(x));
    p2  = 27'(pr2 >>> S);
    pr3 = (84)'($signed(p2)) * (84)'($signed(x));
    p3  = 25'(pr3 >>> S);
    pr4 = (84)'($signed(p3)) * (84)'($signed(x));
    p4  = 23'(pr4 >>> S);
    pr5 = (84)'($signed(p4)) * (84)'($signed(x));
    p5  = 21'(pr5 >>> S);
    pr6 = (84)'($signed(p5)) * (84)'($signed(x));
    p6  = 20'(pr6 >>> S);
    pr7 = (84)'($signed(p6)) * (84)'($signed(x));
    p7  = 18'(pr7 >>> S);
    pr8 = (84)'($signed(p7)) * (84)'($signed(x));
    p8  = 16'(pr8 >>> S);
    pr9 = (84)'($signed(p8)) * (84)'($signed(x));
    p9  = 14'(pr9 >>> S);
    pr10 = (84)'($signed(p9)) * (84)'($signed(x));
    p10  = 12'(pr10 >>> S);
    pr11 = (84)'($signed(p10)) * (84)'($signed(x));
    p11  = 10'(pr11 >>> S);
    pr12 = (84)'($signed(p11)) * (84)'($signed(x));
    p12  = 10'(pr12 >>> S);
    acc[0] = 28'($signed(p0));
    cm1  = (84)'($signed(p1)) * 84'sd3;   // C(1+2,2) = 3
    acc[1] = acc[0] + 28'(cm1);
    cm2  = (84)'($signed(p2)) * 84'sd6;   // C(2+2,2) = 6
    acc[2] = acc[1] + 28'(cm2);
    cm3  = (84)'($signed(p3)) * 84'sd10;   // C(3+2,2) = 10
    acc[3] = acc[2] + 28'(cm3);
    cm4  = (84)'($signed(p4)) * 84'sd15;   // C(4+2,2) = 15
    acc[4] = acc[3] + 28'(cm4);
    cm5  = (84)'($signed(p5)) * 84'sd21;   // C(5+2,2) = 21
    acc[5] = acc[4] + 28'(cm5);
    cm6  = (84)'($signed(p6)) * 84'sd28;   // C(6+2,2) = 28
    acc[6] = acc[5] + 28'(cm6);
    cm7  = (84)'($signed(p7)) * 84'sd36;   // C(7+2,2) = 36
    acc[7] = acc[6] + 28'(cm7);
    cm8  = (84)'($signed(p8)) * 84'sd45;   // C(8+2,2) = 45
    acc[8] = acc[7] + 28'(cm8);
    cm9  = (84)'($signed(p9)) * 84'sd55;   // C(9+2,2) = 55
    acc[9] = acc[8] + 28'(cm9);
    cm10  = (84)'($signed(p10)) * 84'sd66;   // C(10+2,2) = 66
    acc[10] = acc[9] + 28'(cm10);
    cm11  = (84)'($signed(p11)) * 84'sd78;   // C(11+2,2) = 78
    acc[11] = acc[10] + 28'(cm11);
    cm12  = (84)'($signed(p12)) * 84'sd91;   // C(12+2,2) = 91
    acc[12] = acc[11] + 28'(cm12);
    inv3 = acc[12];
  end
endmodule
`default_nettype wire
