// zcasc_u.sv -- GENERATED. THE DERIVED CASCADE, UNROLLED so the literals are LITERALS.
//   the FOLDED version (zcascade.sv) indexed FA[k] by a runtime counter = a phase->value
//   TABLE, which the work order forbids, and it synthesised to 5,990 LUT. This is the
//   same math with every constant fixed at elaboration.
//   ⛔ the high rungs carry BIG literals: F(39) = 63,245,986 (26 b). M53 measured a 10-bit
//      literal multiply at 410 LUT, so this may still lose. MEASURING, not predicting.
`default_nettype none
module zcasc_u #(parameter int W = 28, parameter int S = 24) (
    input  var logic signed [W-1:0] man,
    output var logic signed [W-1:0] inv3a,
    output var logic signed [W-1:0] inv3b
);
  logic signed [W-1:0] xa [0:40];
  logic signed [W-1:0] xb [0:40];
  logic signed [W-1:0] pa [0:40];
  logic signed [W-1:0] pb [0:40];
  logic signed [2*W-1:0] ta1, tb1;
  logic signed [W:0] dp1;  logic signed [1:0] d1;
  logic signed [2*W-1:0] ta2, tb2;
  logic signed [W:0] dp2;  logic signed [1:0] d2;
  logic signed [2*W-1:0] ta3, tb3;
  logic signed [W:0] dp3;  logic signed [1:0] d3;
  logic signed [2*W-1:0] ta4, tb4;
  logic signed [W:0] dp4;  logic signed [1:0] d4;
  logic signed [2*W-1:0] ta5, tb5;
  logic signed [W:0] dp5;  logic signed [1:0] d5;
  logic signed [2*W-1:0] ta6, tb6;
  logic signed [W:0] dp6;  logic signed [1:0] d6;
  logic signed [2*W-1:0] ta7, tb7;
  logic signed [W:0] dp7;  logic signed [1:0] d7;
  logic signed [2*W-1:0] ta8, tb8;
  logic signed [W:0] dp8;  logic signed [1:0] d8;
  logic signed [2*W-1:0] ta9, tb9;
  logic signed [W:0] dp9;  logic signed [1:0] d9;
  logic signed [2*W-1:0] ta10, tb10;
  logic signed [W:0] dp10;  logic signed [1:0] d10;
  logic signed [2*W-1:0] ta11, tb11;
  logic signed [W:0] dp11;  logic signed [1:0] d11;
  logic signed [2*W-1:0] ta12, tb12;
  logic signed [W:0] dp12;  logic signed [1:0] d12;
  logic signed [2*W-1:0] ta13, tb13;
  logic signed [W:0] dp13;  logic signed [1:0] d13;
  logic signed [2*W-1:0] ta14, tb14;
  logic signed [W:0] dp14;  logic signed [1:0] d14;
  logic signed [2*W-1:0] ta15, tb15;
  logic signed [W:0] dp15;  logic signed [1:0] d15;
  logic signed [2*W-1:0] ta16, tb16;
  logic signed [W:0] dp16;  logic signed [1:0] d16;
  logic signed [2*W-1:0] ta17, tb17;
  logic signed [W:0] dp17;  logic signed [1:0] d17;
  logic signed [2*W-1:0] ta18, tb18;
  logic signed [W:0] dp18;  logic signed [1:0] d18;
  logic signed [2*W-1:0] ta19, tb19;
  logic signed [W:0] dp19;  logic signed [1:0] d19;
  logic signed [2*W-1:0] ta20, tb20;
  logic signed [W:0] dp20;  logic signed [1:0] d20;
  logic signed [2*W-1:0] ta21, tb21;
  logic signed [W:0] dp21;  logic signed [1:0] d21;
  logic signed [2*W-1:0] ta22, tb22;
  logic signed [W:0] dp22;  logic signed [1:0] d22;
  logic signed [2*W-1:0] ta23, tb23;
  logic signed [W:0] dp23;  logic signed [1:0] d23;
  logic signed [2*W-1:0] ta24, tb24;
  logic signed [W:0] dp24;  logic signed [1:0] d24;
  logic signed [2*W-1:0] ta25, tb25;
  logic signed [W:0] dp25;  logic signed [1:0] d25;
  logic signed [2*W-1:0] ta26, tb26;
  logic signed [W:0] dp26;  logic signed [1:0] d26;
  logic signed [2*W-1:0] ta27, tb27;
  logic signed [W:0] dp27;  logic signed [1:0] d27;
  logic signed [2*W-1:0] ta28, tb28;
  logic signed [W:0] dp28;  logic signed [1:0] d28;
  logic signed [2*W-1:0] ta29, tb29;
  logic signed [W:0] dp29;  logic signed [1:0] d29;
  logic signed [2*W-1:0] ta30, tb30;
  logic signed [W:0] dp30;  logic signed [1:0] d30;
  logic signed [2*W-1:0] ta31, tb31;
  logic signed [W:0] dp31;  logic signed [1:0] d31;
  logic signed [2*W-1:0] ta32, tb32;
  logic signed [W:0] dp32;  logic signed [1:0] d32;
  logic signed [2*W-1:0] ta33, tb33;
  logic signed [W:0] dp33;  logic signed [1:0] d33;
  logic signed [2*W-1:0] ta34, tb34;
  logic signed [W:0] dp34;  logic signed [1:0] d34;
  logic signed [2*W-1:0] ta35, tb35;
  logic signed [W:0] dp35;  logic signed [1:0] d35;
  logic signed [2*W-1:0] ta36, tb36;
  logic signed [W:0] dp36;  logic signed [1:0] d36;
  logic signed [2*W-1:0] ta37, tb37;
  logic signed [W:0] dp37;  logic signed [1:0] d37;
  logic signed [2*W-1:0] ta38, tb38;
  logic signed [W:0] dp38;  logic signed [1:0] d38;
  logic signed [2*W-1:0] ta39, tb39;
  logic signed [W:0] dp39;  logic signed [1:0] d39;
  logic signed [2*W-1:0] ta40, tb40;
  logic signed [W:0] dp40;  logic signed [1:0] d40;
  always_comb begin
    xa[0] = man; xb[0] = '0;
    pa[0] = W'(1) <<< 24; pb[0] = '0;
    // rung 1: x*phi^1 >> 1   literals F(0)=0  F(1)=1
    ta1 = ($signed(xa[0])*56'sd0 + $signed(xb[0])*56'sd1) >>> 1;
    tb1 = ($signed(xa[0])*56'sd1 + $signed(xb[0])*56'sd1) >>> 1;
    dp1 = $signed(xa[0]) + $signed(ta1[W-1:0]) - $signed(W'(1)<<<24);
    d1  = (dp1 < 0) ? 1 : -1;
    xa[1] = xa[0] + (d1==1 ? W'(ta1) : -W'(ta1));
    xb[1] = xb[0] + (d1==1 ? W'(tb1) : -W'(tb1));
    pa[1] = pa[0] + (d1==1 ? W'(3*ta1) : -W'(3*ta1));
    pb[1] = pb[0] + (d1==1 ? W'(3*tb1) : -W'(3*tb1));
    // rung 2: x*phi^2 >> 2   literals F(1)=1  F(2)=1
    ta2 = ($signed(xa[1])*56'sd1 + $signed(xb[1])*56'sd1) >>> 2;
    tb2 = ($signed(xa[1])*56'sd1 + $signed(xb[1])*56'sd2) >>> 2;
    dp2 = $signed(xa[1]) + $signed(ta2[W-1:0]) - $signed(W'(1)<<<24);
    d2  = (dp2 < 0) ? 1 : -1;
    xa[2] = xa[1] + (d2==1 ? W'(ta2) : -W'(ta2));
    xb[2] = xb[1] + (d2==1 ? W'(tb2) : -W'(tb2));
    pa[2] = pa[1] + (d2==1 ? W'(3*ta2) : -W'(3*ta2));
    pb[2] = pb[1] + (d2==1 ? W'(3*tb2) : -W'(3*tb2));
    // rung 3: x*phi^3 >> 3   literals F(2)=1  F(3)=2
    ta3 = ($signed(xa[2])*56'sd1 + $signed(xb[2])*56'sd2) >>> 3;
    tb3 = ($signed(xa[2])*56'sd2 + $signed(xb[2])*56'sd3) >>> 3;
    dp3 = $signed(xa[2]) + $signed(ta3[W-1:0]) - $signed(W'(1)<<<24);
    d3  = (dp3 < 0) ? 1 : -1;
    xa[3] = xa[2] + (d3==1 ? W'(ta3) : -W'(ta3));
    xb[3] = xb[2] + (d3==1 ? W'(tb3) : -W'(tb3));
    pa[3] = pa[2] + (d3==1 ? W'(3*ta3) : -W'(3*ta3));
    pb[3] = pb[2] + (d3==1 ? W'(3*tb3) : -W'(3*tb3));
    // rung 4: x*phi^4 >> 4   literals F(3)=2  F(4)=3
    ta4 = ($signed(xa[3])*56'sd2 + $signed(xb[3])*56'sd3) >>> 4;
    tb4 = ($signed(xa[3])*56'sd3 + $signed(xb[3])*56'sd5) >>> 4;
    dp4 = $signed(xa[3]) + $signed(ta4[W-1:0]) - $signed(W'(1)<<<24);
    d4  = (dp4 < 0) ? 1 : -1;
    xa[4] = xa[3] + (d4==1 ? W'(ta4) : -W'(ta4));
    xb[4] = xb[3] + (d4==1 ? W'(tb4) : -W'(tb4));
    pa[4] = pa[3] + (d4==1 ? W'(3*ta4) : -W'(3*ta4));
    pb[4] = pb[3] + (d4==1 ? W'(3*tb4) : -W'(3*tb4));
    // rung 5: x*phi^5 >> 5   literals F(4)=3  F(5)=5
    ta5 = ($signed(xa[4])*56'sd3 + $signed(xb[4])*56'sd5) >>> 5;
    tb5 = ($signed(xa[4])*56'sd5 + $signed(xb[4])*56'sd8) >>> 5;
    dp5 = $signed(xa[4]) + $signed(ta5[W-1:0]) - $signed(W'(1)<<<24);
    d5  = (dp5 < 0) ? 1 : -1;
    xa[5] = xa[4] + (d5==1 ? W'(ta5) : -W'(ta5));
    xb[5] = xb[4] + (d5==1 ? W'(tb5) : -W'(tb5));
    pa[5] = pa[4] + (d5==1 ? W'(3*ta5) : -W'(3*ta5));
    pb[5] = pb[4] + (d5==1 ? W'(3*tb5) : -W'(3*tb5));
    // rung 6: x*phi^6 >> 6   literals F(5)=5  F(6)=8
    ta6 = ($signed(xa[5])*56'sd5 + $signed(xb[5])*56'sd8) >>> 6;
    tb6 = ($signed(xa[5])*56'sd8 + $signed(xb[5])*56'sd13) >>> 6;
    dp6 = $signed(xa[5]) + $signed(ta6[W-1:0]) - $signed(W'(1)<<<24);
    d6  = (dp6 < 0) ? 1 : -1;
    xa[6] = xa[5] + (d6==1 ? W'(ta6) : -W'(ta6));
    xb[6] = xb[5] + (d6==1 ? W'(tb6) : -W'(tb6));
    pa[6] = pa[5] + (d6==1 ? W'(3*ta6) : -W'(3*ta6));
    pb[6] = pb[5] + (d6==1 ? W'(3*tb6) : -W'(3*tb6));
    // rung 7: x*phi^7 >> 7   literals F(6)=8  F(7)=13
    ta7 = ($signed(xa[6])*56'sd8 + $signed(xb[6])*56'sd13) >>> 7;
    tb7 = ($signed(xa[6])*56'sd13 + $signed(xb[6])*56'sd21) >>> 7;
    dp7 = $signed(xa[6]) + $signed(ta7[W-1:0]) - $signed(W'(1)<<<24);
    d7  = (dp7 < 0) ? 1 : -1;
    xa[7] = xa[6] + (d7==1 ? W'(ta7) : -W'(ta7));
    xb[7] = xb[6] + (d7==1 ? W'(tb7) : -W'(tb7));
    pa[7] = pa[6] + (d7==1 ? W'(3*ta7) : -W'(3*ta7));
    pb[7] = pb[6] + (d7==1 ? W'(3*tb7) : -W'(3*tb7));
    // rung 8: x*phi^8 >> 8   literals F(7)=13  F(8)=21
    ta8 = ($signed(xa[7])*56'sd13 + $signed(xb[7])*56'sd21) >>> 8;
    tb8 = ($signed(xa[7])*56'sd21 + $signed(xb[7])*56'sd34) >>> 8;
    dp8 = $signed(xa[7]) + $signed(ta8[W-1:0]) - $signed(W'(1)<<<24);
    d8  = (dp8 < 0) ? 1 : -1;
    xa[8] = xa[7] + (d8==1 ? W'(ta8) : -W'(ta8));
    xb[8] = xb[7] + (d8==1 ? W'(tb8) : -W'(tb8));
    pa[8] = pa[7] + (d8==1 ? W'(3*ta8) : -W'(3*ta8));
    pb[8] = pb[7] + (d8==1 ? W'(3*tb8) : -W'(3*tb8));
    // rung 9: x*phi^9 >> 9   literals F(8)=21  F(9)=34
    ta9 = ($signed(xa[8])*56'sd21 + $signed(xb[8])*56'sd34) >>> 9;
    tb9 = ($signed(xa[8])*56'sd34 + $signed(xb[8])*56'sd55) >>> 9;
    dp9 = $signed(xa[8]) + $signed(ta9[W-1:0]) - $signed(W'(1)<<<24);
    d9  = (dp9 < 0) ? 1 : -1;
    xa[9] = xa[8] + (d9==1 ? W'(ta9) : -W'(ta9));
    xb[9] = xb[8] + (d9==1 ? W'(tb9) : -W'(tb9));
    pa[9] = pa[8] + (d9==1 ? W'(3*ta9) : -W'(3*ta9));
    pb[9] = pb[8] + (d9==1 ? W'(3*tb9) : -W'(3*tb9));
    // rung 10: x*phi^10 >> 10   literals F(9)=34  F(10)=55
    ta10 = ($signed(xa[9])*56'sd34 + $signed(xb[9])*56'sd55) >>> 10;
    tb10 = ($signed(xa[9])*56'sd55 + $signed(xb[9])*56'sd89) >>> 10;
    dp10 = $signed(xa[9]) + $signed(ta10[W-1:0]) - $signed(W'(1)<<<24);
    d10  = (dp10 < 0) ? 1 : -1;
    xa[10] = xa[9] + (d10==1 ? W'(ta10) : -W'(ta10));
    xb[10] = xb[9] + (d10==1 ? W'(tb10) : -W'(tb10));
    pa[10] = pa[9] + (d10==1 ? W'(3*ta10) : -W'(3*ta10));
    pb[10] = pb[9] + (d10==1 ? W'(3*tb10) : -W'(3*tb10));
    // rung 11: x*phi^11 >> 11   literals F(10)=55  F(11)=89
    ta11 = ($signed(xa[10])*56'sd55 + $signed(xb[10])*56'sd89) >>> 11;
    tb11 = ($signed(xa[10])*56'sd89 + $signed(xb[10])*56'sd144) >>> 11;
    dp11 = $signed(xa[10]) + $signed(ta11[W-1:0]) - $signed(W'(1)<<<24);
    d11  = (dp11 < 0) ? 1 : -1;
    xa[11] = xa[10] + (d11==1 ? W'(ta11) : -W'(ta11));
    xb[11] = xb[10] + (d11==1 ? W'(tb11) : -W'(tb11));
    pa[11] = pa[10] + (d11==1 ? W'(3*ta11) : -W'(3*ta11));
    pb[11] = pb[10] + (d11==1 ? W'(3*tb11) : -W'(3*tb11));
    // rung 12: x*phi^12 >> 12   literals F(11)=89  F(12)=144
    ta12 = ($signed(xa[11])*56'sd89 + $signed(xb[11])*56'sd144) >>> 12;
    tb12 = ($signed(xa[11])*56'sd144 + $signed(xb[11])*56'sd233) >>> 12;
    dp12 = $signed(xa[11]) + $signed(ta12[W-1:0]) - $signed(W'(1)<<<24);
    d12  = (dp12 < 0) ? 1 : -1;
    xa[12] = xa[11] + (d12==1 ? W'(ta12) : -W'(ta12));
    xb[12] = xb[11] + (d12==1 ? W'(tb12) : -W'(tb12));
    pa[12] = pa[11] + (d12==1 ? W'(3*ta12) : -W'(3*ta12));
    pb[12] = pb[11] + (d12==1 ? W'(3*tb12) : -W'(3*tb12));
    // rung 13: x*phi^13 >> 13   literals F(12)=144  F(13)=233
    ta13 = ($signed(xa[12])*56'sd144 + $signed(xb[12])*56'sd233) >>> 13;
    tb13 = ($signed(xa[12])*56'sd233 + $signed(xb[12])*56'sd377) >>> 13;
    dp13 = $signed(xa[12]) + $signed(ta13[W-1:0]) - $signed(W'(1)<<<24);
    d13  = (dp13 < 0) ? 1 : -1;
    xa[13] = xa[12] + (d13==1 ? W'(ta13) : -W'(ta13));
    xb[13] = xb[12] + (d13==1 ? W'(tb13) : -W'(tb13));
    pa[13] = pa[12] + (d13==1 ? W'(3*ta13) : -W'(3*ta13));
    pb[13] = pb[12] + (d13==1 ? W'(3*tb13) : -W'(3*tb13));
    // rung 14: x*phi^14 >> 14   literals F(13)=233  F(14)=377
    ta14 = ($signed(xa[13])*56'sd233 + $signed(xb[13])*56'sd377) >>> 14;
    tb14 = ($signed(xa[13])*56'sd377 + $signed(xb[13])*56'sd610) >>> 14;
    dp14 = $signed(xa[13]) + $signed(ta14[W-1:0]) - $signed(W'(1)<<<24);
    d14  = (dp14 < 0) ? 1 : -1;
    xa[14] = xa[13] + (d14==1 ? W'(ta14) : -W'(ta14));
    xb[14] = xb[13] + (d14==1 ? W'(tb14) : -W'(tb14));
    pa[14] = pa[13] + (d14==1 ? W'(3*ta14) : -W'(3*ta14));
    pb[14] = pb[13] + (d14==1 ? W'(3*tb14) : -W'(3*tb14));
    // rung 15: x*phi^15 >> 15   literals F(14)=377  F(15)=610
    ta15 = ($signed(xa[14])*56'sd377 + $signed(xb[14])*56'sd610) >>> 15;
    tb15 = ($signed(xa[14])*56'sd610 + $signed(xb[14])*56'sd987) >>> 15;
    dp15 = $signed(xa[14]) + $signed(ta15[W-1:0]) - $signed(W'(1)<<<24);
    d15  = (dp15 < 0) ? 1 : -1;
    xa[15] = xa[14] + (d15==1 ? W'(ta15) : -W'(ta15));
    xb[15] = xb[14] + (d15==1 ? W'(tb15) : -W'(tb15));
    pa[15] = pa[14] + (d15==1 ? W'(3*ta15) : -W'(3*ta15));
    pb[15] = pb[14] + (d15==1 ? W'(3*tb15) : -W'(3*tb15));
    // rung 16: x*phi^16 >> 16   literals F(15)=610  F(16)=987
    ta16 = ($signed(xa[15])*56'sd610 + $signed(xb[15])*56'sd987) >>> 16;
    tb16 = ($signed(xa[15])*56'sd987 + $signed(xb[15])*56'sd1597) >>> 16;
    dp16 = $signed(xa[15]) + $signed(ta16[W-1:0]) - $signed(W'(1)<<<24);
    d16  = (dp16 < 0) ? 1 : -1;
    xa[16] = xa[15] + (d16==1 ? W'(ta16) : -W'(ta16));
    xb[16] = xb[15] + (d16==1 ? W'(tb16) : -W'(tb16));
    pa[16] = pa[15] + (d16==1 ? W'(3*ta16) : -W'(3*ta16));
    pb[16] = pb[15] + (d16==1 ? W'(3*tb16) : -W'(3*tb16));
    // rung 17: x*phi^17 >> 17   literals F(16)=987  F(17)=1597
    ta17 = ($signed(xa[16])*56'sd987 + $signed(xb[16])*56'sd1597) >>> 17;
    tb17 = ($signed(xa[16])*56'sd1597 + $signed(xb[16])*56'sd2584) >>> 17;
    dp17 = $signed(xa[16]) + $signed(ta17[W-1:0]) - $signed(W'(1)<<<24);
    d17  = (dp17 < 0) ? 1 : -1;
    xa[17] = xa[16] + (d17==1 ? W'(ta17) : -W'(ta17));
    xb[17] = xb[16] + (d17==1 ? W'(tb17) : -W'(tb17));
    pa[17] = pa[16] + (d17==1 ? W'(3*ta17) : -W'(3*ta17));
    pb[17] = pb[16] + (d17==1 ? W'(3*tb17) : -W'(3*tb17));
    // rung 18: x*phi^18 >> 18   literals F(17)=1597  F(18)=2584
    ta18 = ($signed(xa[17])*56'sd1597 + $signed(xb[17])*56'sd2584) >>> 18;
    tb18 = ($signed(xa[17])*56'sd2584 + $signed(xb[17])*56'sd4181) >>> 18;
    dp18 = $signed(xa[17]) + $signed(ta18[W-1:0]) - $signed(W'(1)<<<24);
    d18  = (dp18 < 0) ? 1 : -1;
    xa[18] = xa[17] + (d18==1 ? W'(ta18) : -W'(ta18));
    xb[18] = xb[17] + (d18==1 ? W'(tb18) : -W'(tb18));
    pa[18] = pa[17] + (d18==1 ? W'(3*ta18) : -W'(3*ta18));
    pb[18] = pb[17] + (d18==1 ? W'(3*tb18) : -W'(3*tb18));
    // rung 19: x*phi^19 >> 19   literals F(18)=2584  F(19)=4181
    ta19 = ($signed(xa[18])*56'sd2584 + $signed(xb[18])*56'sd4181) >>> 19;
    tb19 = ($signed(xa[18])*56'sd4181 + $signed(xb[18])*56'sd6765) >>> 19;
    dp19 = $signed(xa[18]) + $signed(ta19[W-1:0]) - $signed(W'(1)<<<24);
    d19  = (dp19 < 0) ? 1 : -1;
    xa[19] = xa[18] + (d19==1 ? W'(ta19) : -W'(ta19));
    xb[19] = xb[18] + (d19==1 ? W'(tb19) : -W'(tb19));
    pa[19] = pa[18] + (d19==1 ? W'(3*ta19) : -W'(3*ta19));
    pb[19] = pb[18] + (d19==1 ? W'(3*tb19) : -W'(3*tb19));
    // rung 20: x*phi^20 >> 20   literals F(19)=4181  F(20)=6765
    ta20 = ($signed(xa[19])*56'sd4181 + $signed(xb[19])*56'sd6765) >>> 20;
    tb20 = ($signed(xa[19])*56'sd6765 + $signed(xb[19])*56'sd10946) >>> 20;
    dp20 = $signed(xa[19]) + $signed(ta20[W-1:0]) - $signed(W'(1)<<<24);
    d20  = (dp20 < 0) ? 1 : -1;
    xa[20] = xa[19] + (d20==1 ? W'(ta20) : -W'(ta20));
    xb[20] = xb[19] + (d20==1 ? W'(tb20) : -W'(tb20));
    pa[20] = pa[19] + (d20==1 ? W'(3*ta20) : -W'(3*ta20));
    pb[20] = pb[19] + (d20==1 ? W'(3*tb20) : -W'(3*tb20));
    // rung 21: x*phi^21 >> 21   literals F(20)=6765  F(21)=10946
    ta21 = ($signed(xa[20])*56'sd6765 + $signed(xb[20])*56'sd10946) >>> 21;
    tb21 = ($signed(xa[20])*56'sd10946 + $signed(xb[20])*56'sd17711) >>> 21;
    dp21 = $signed(xa[20]) + $signed(ta21[W-1:0]) - $signed(W'(1)<<<24);
    d21  = (dp21 < 0) ? 1 : -1;
    xa[21] = xa[20] + (d21==1 ? W'(ta21) : -W'(ta21));
    xb[21] = xb[20] + (d21==1 ? W'(tb21) : -W'(tb21));
    pa[21] = pa[20] + (d21==1 ? W'(3*ta21) : -W'(3*ta21));
    pb[21] = pb[20] + (d21==1 ? W'(3*tb21) : -W'(3*tb21));
    // rung 22: x*phi^22 >> 22   literals F(21)=10946  F(22)=17711
    ta22 = ($signed(xa[21])*56'sd10946 + $signed(xb[21])*56'sd17711) >>> 22;
    tb22 = ($signed(xa[21])*56'sd17711 + $signed(xb[21])*56'sd28657) >>> 22;
    dp22 = $signed(xa[21]) + $signed(ta22[W-1:0]) - $signed(W'(1)<<<24);
    d22  = (dp22 < 0) ? 1 : -1;
    xa[22] = xa[21] + (d22==1 ? W'(ta22) : -W'(ta22));
    xb[22] = xb[21] + (d22==1 ? W'(tb22) : -W'(tb22));
    pa[22] = pa[21] + (d22==1 ? W'(3*ta22) : -W'(3*ta22));
    pb[22] = pb[21] + (d22==1 ? W'(3*tb22) : -W'(3*tb22));
    // rung 23: x*phi^23 >> 23   literals F(22)=17711  F(23)=28657
    ta23 = ($signed(xa[22])*56'sd17711 + $signed(xb[22])*56'sd28657) >>> 23;
    tb23 = ($signed(xa[22])*56'sd28657 + $signed(xb[22])*56'sd46368) >>> 23;
    dp23 = $signed(xa[22]) + $signed(ta23[W-1:0]) - $signed(W'(1)<<<24);
    d23  = (dp23 < 0) ? 1 : -1;
    xa[23] = xa[22] + (d23==1 ? W'(ta23) : -W'(ta23));
    xb[23] = xb[22] + (d23==1 ? W'(tb23) : -W'(tb23));
    pa[23] = pa[22] + (d23==1 ? W'(3*ta23) : -W'(3*ta23));
    pb[23] = pb[22] + (d23==1 ? W'(3*tb23) : -W'(3*tb23));
    // rung 24: x*phi^24 >> 24   literals F(23)=28657  F(24)=46368
    ta24 = ($signed(xa[23])*56'sd28657 + $signed(xb[23])*56'sd46368) >>> 24;
    tb24 = ($signed(xa[23])*56'sd46368 + $signed(xb[23])*56'sd75025) >>> 24;
    dp24 = $signed(xa[23]) + $signed(ta24[W-1:0]) - $signed(W'(1)<<<24);
    d24  = (dp24 < 0) ? 1 : -1;
    xa[24] = xa[23] + (d24==1 ? W'(ta24) : -W'(ta24));
    xb[24] = xb[23] + (d24==1 ? W'(tb24) : -W'(tb24));
    pa[24] = pa[23] + (d24==1 ? W'(3*ta24) : -W'(3*ta24));
    pb[24] = pb[23] + (d24==1 ? W'(3*tb24) : -W'(3*tb24));
    // rung 25: x*phi^25 >> 25   literals F(24)=46368  F(25)=75025
    ta25 = ($signed(xa[24])*56'sd46368 + $signed(xb[24])*56'sd75025) >>> 25;
    tb25 = ($signed(xa[24])*56'sd75025 + $signed(xb[24])*56'sd121393) >>> 25;
    dp25 = $signed(xa[24]) + $signed(ta25[W-1:0]) - $signed(W'(1)<<<24);
    d25  = (dp25 < 0) ? 1 : -1;
    xa[25] = xa[24] + (d25==1 ? W'(ta25) : -W'(ta25));
    xb[25] = xb[24] + (d25==1 ? W'(tb25) : -W'(tb25));
    pa[25] = pa[24] + (d25==1 ? W'(3*ta25) : -W'(3*ta25));
    pb[25] = pb[24] + (d25==1 ? W'(3*tb25) : -W'(3*tb25));
    // rung 26: x*phi^26 >> 26   literals F(25)=75025  F(26)=121393
    ta26 = ($signed(xa[25])*56'sd75025 + $signed(xb[25])*56'sd121393) >>> 26;
    tb26 = ($signed(xa[25])*56'sd121393 + $signed(xb[25])*56'sd196418) >>> 26;
    dp26 = $signed(xa[25]) + $signed(ta26[W-1:0]) - $signed(W'(1)<<<24);
    d26  = (dp26 < 0) ? 1 : -1;
    xa[26] = xa[25] + (d26==1 ? W'(ta26) : -W'(ta26));
    xb[26] = xb[25] + (d26==1 ? W'(tb26) : -W'(tb26));
    pa[26] = pa[25] + (d26==1 ? W'(3*ta26) : -W'(3*ta26));
    pb[26] = pb[25] + (d26==1 ? W'(3*tb26) : -W'(3*tb26));
    // rung 27: x*phi^27 >> 27   literals F(26)=121393  F(27)=196418
    ta27 = ($signed(xa[26])*56'sd121393 + $signed(xb[26])*56'sd196418) >>> 27;
    tb27 = ($signed(xa[26])*56'sd196418 + $signed(xb[26])*56'sd317811) >>> 27;
    dp27 = $signed(xa[26]) + $signed(ta27[W-1:0]) - $signed(W'(1)<<<24);
    d27  = (dp27 < 0) ? 1 : -1;
    xa[27] = xa[26] + (d27==1 ? W'(ta27) : -W'(ta27));
    xb[27] = xb[26] + (d27==1 ? W'(tb27) : -W'(tb27));
    pa[27] = pa[26] + (d27==1 ? W'(3*ta27) : -W'(3*ta27));
    pb[27] = pb[26] + (d27==1 ? W'(3*tb27) : -W'(3*tb27));
    // rung 28: x*phi^28 >> 28   literals F(27)=196418  F(28)=317811
    ta28 = ($signed(xa[27])*56'sd196418 + $signed(xb[27])*56'sd317811) >>> 28;
    tb28 = ($signed(xa[27])*56'sd317811 + $signed(xb[27])*56'sd514229) >>> 28;
    dp28 = $signed(xa[27]) + $signed(ta28[W-1:0]) - $signed(W'(1)<<<24);
    d28  = (dp28 < 0) ? 1 : -1;
    xa[28] = xa[27] + (d28==1 ? W'(ta28) : -W'(ta28));
    xb[28] = xb[27] + (d28==1 ? W'(tb28) : -W'(tb28));
    pa[28] = pa[27] + (d28==1 ? W'(3*ta28) : -W'(3*ta28));
    pb[28] = pb[27] + (d28==1 ? W'(3*tb28) : -W'(3*tb28));
    // rung 29: x*phi^29 >> 29   literals F(28)=317811  F(29)=514229
    ta29 = ($signed(xa[28])*56'sd317811 + $signed(xb[28])*56'sd514229) >>> 29;
    tb29 = ($signed(xa[28])*56'sd514229 + $signed(xb[28])*56'sd832040) >>> 29;
    dp29 = $signed(xa[28]) + $signed(ta29[W-1:0]) - $signed(W'(1)<<<24);
    d29  = (dp29 < 0) ? 1 : -1;
    xa[29] = xa[28] + (d29==1 ? W'(ta29) : -W'(ta29));
    xb[29] = xb[28] + (d29==1 ? W'(tb29) : -W'(tb29));
    pa[29] = pa[28] + (d29==1 ? W'(3*ta29) : -W'(3*ta29));
    pb[29] = pb[28] + (d29==1 ? W'(3*tb29) : -W'(3*tb29));
    // rung 30: x*phi^30 >> 30   literals F(29)=514229  F(30)=832040
    ta30 = ($signed(xa[29])*56'sd514229 + $signed(xb[29])*56'sd832040) >>> 30;
    tb30 = ($signed(xa[29])*56'sd832040 + $signed(xb[29])*56'sd1346269) >>> 30;
    dp30 = $signed(xa[29]) + $signed(ta30[W-1:0]) - $signed(W'(1)<<<24);
    d30  = (dp30 < 0) ? 1 : -1;
    xa[30] = xa[29] + (d30==1 ? W'(ta30) : -W'(ta30));
    xb[30] = xb[29] + (d30==1 ? W'(tb30) : -W'(tb30));
    pa[30] = pa[29] + (d30==1 ? W'(3*ta30) : -W'(3*ta30));
    pb[30] = pb[29] + (d30==1 ? W'(3*tb30) : -W'(3*tb30));
    // rung 31: x*phi^31 >> 31   literals F(30)=832040  F(31)=1346269
    ta31 = ($signed(xa[30])*56'sd832040 + $signed(xb[30])*56'sd1346269) >>> 31;
    tb31 = ($signed(xa[30])*56'sd1346269 + $signed(xb[30])*56'sd2178309) >>> 31;
    dp31 = $signed(xa[30]) + $signed(ta31[W-1:0]) - $signed(W'(1)<<<24);
    d31  = (dp31 < 0) ? 1 : -1;
    xa[31] = xa[30] + (d31==1 ? W'(ta31) : -W'(ta31));
    xb[31] = xb[30] + (d31==1 ? W'(tb31) : -W'(tb31));
    pa[31] = pa[30] + (d31==1 ? W'(3*ta31) : -W'(3*ta31));
    pb[31] = pb[30] + (d31==1 ? W'(3*tb31) : -W'(3*tb31));
    // rung 32: x*phi^32 >> 32   literals F(31)=1346269  F(32)=2178309
    ta32 = ($signed(xa[31])*56'sd1346269 + $signed(xb[31])*56'sd2178309) >>> 32;
    tb32 = ($signed(xa[31])*56'sd2178309 + $signed(xb[31])*56'sd3524578) >>> 32;
    dp32 = $signed(xa[31]) + $signed(ta32[W-1:0]) - $signed(W'(1)<<<24);
    d32  = (dp32 < 0) ? 1 : -1;
    xa[32] = xa[31] + (d32==1 ? W'(ta32) : -W'(ta32));
    xb[32] = xb[31] + (d32==1 ? W'(tb32) : -W'(tb32));
    pa[32] = pa[31] + (d32==1 ? W'(3*ta32) : -W'(3*ta32));
    pb[32] = pb[31] + (d32==1 ? W'(3*tb32) : -W'(3*tb32));
    // rung 33: x*phi^33 >> 33   literals F(32)=2178309  F(33)=3524578
    ta33 = ($signed(xa[32])*56'sd2178309 + $signed(xb[32])*56'sd3524578) >>> 33;
    tb33 = ($signed(xa[32])*56'sd3524578 + $signed(xb[32])*56'sd5702887) >>> 33;
    dp33 = $signed(xa[32]) + $signed(ta33[W-1:0]) - $signed(W'(1)<<<24);
    d33  = (dp33 < 0) ? 1 : -1;
    xa[33] = xa[32] + (d33==1 ? W'(ta33) : -W'(ta33));
    xb[33] = xb[32] + (d33==1 ? W'(tb33) : -W'(tb33));
    pa[33] = pa[32] + (d33==1 ? W'(3*ta33) : -W'(3*ta33));
    pb[33] = pb[32] + (d33==1 ? W'(3*tb33) : -W'(3*tb33));
    // rung 34: x*phi^34 >> 34   literals F(33)=3524578  F(34)=5702887
    ta34 = ($signed(xa[33])*56'sd3524578 + $signed(xb[33])*56'sd5702887) >>> 34;
    tb34 = ($signed(xa[33])*56'sd5702887 + $signed(xb[33])*56'sd9227465) >>> 34;
    dp34 = $signed(xa[33]) + $signed(ta34[W-1:0]) - $signed(W'(1)<<<24);
    d34  = (dp34 < 0) ? 1 : -1;
    xa[34] = xa[33] + (d34==1 ? W'(ta34) : -W'(ta34));
    xb[34] = xb[33] + (d34==1 ? W'(tb34) : -W'(tb34));
    pa[34] = pa[33] + (d34==1 ? W'(3*ta34) : -W'(3*ta34));
    pb[34] = pb[33] + (d34==1 ? W'(3*tb34) : -W'(3*tb34));
    // rung 35: x*phi^35 >> 35   literals F(34)=5702887  F(35)=9227465
    ta35 = ($signed(xa[34])*56'sd5702887 + $signed(xb[34])*56'sd9227465) >>> 35;
    tb35 = ($signed(xa[34])*56'sd9227465 + $signed(xb[34])*56'sd14930352) >>> 35;
    dp35 = $signed(xa[34]) + $signed(ta35[W-1:0]) - $signed(W'(1)<<<24);
    d35  = (dp35 < 0) ? 1 : -1;
    xa[35] = xa[34] + (d35==1 ? W'(ta35) : -W'(ta35));
    xb[35] = xb[34] + (d35==1 ? W'(tb35) : -W'(tb35));
    pa[35] = pa[34] + (d35==1 ? W'(3*ta35) : -W'(3*ta35));
    pb[35] = pb[34] + (d35==1 ? W'(3*tb35) : -W'(3*tb35));
    // rung 36: x*phi^36 >> 36   literals F(35)=9227465  F(36)=14930352
    ta36 = ($signed(xa[35])*56'sd9227465 + $signed(xb[35])*56'sd14930352) >>> 36;
    tb36 = ($signed(xa[35])*56'sd14930352 + $signed(xb[35])*56'sd24157817) >>> 36;
    dp36 = $signed(xa[35]) + $signed(ta36[W-1:0]) - $signed(W'(1)<<<24);
    d36  = (dp36 < 0) ? 1 : -1;
    xa[36] = xa[35] + (d36==1 ? W'(ta36) : -W'(ta36));
    xb[36] = xb[35] + (d36==1 ? W'(tb36) : -W'(tb36));
    pa[36] = pa[35] + (d36==1 ? W'(3*ta36) : -W'(3*ta36));
    pb[36] = pb[35] + (d36==1 ? W'(3*tb36) : -W'(3*tb36));
    // rung 37: x*phi^37 >> 37   literals F(36)=14930352  F(37)=24157817
    ta37 = ($signed(xa[36])*56'sd14930352 + $signed(xb[36])*56'sd24157817) >>> 37;
    tb37 = ($signed(xa[36])*56'sd24157817 + $signed(xb[36])*56'sd39088169) >>> 37;
    dp37 = $signed(xa[36]) + $signed(ta37[W-1:0]) - $signed(W'(1)<<<24);
    d37  = (dp37 < 0) ? 1 : -1;
    xa[37] = xa[36] + (d37==1 ? W'(ta37) : -W'(ta37));
    xb[37] = xb[36] + (d37==1 ? W'(tb37) : -W'(tb37));
    pa[37] = pa[36] + (d37==1 ? W'(3*ta37) : -W'(3*ta37));
    pb[37] = pb[36] + (d37==1 ? W'(3*tb37) : -W'(3*tb37));
    // rung 38: x*phi^38 >> 38   literals F(37)=24157817  F(38)=39088169
    ta38 = ($signed(xa[37])*56'sd24157817 + $signed(xb[37])*56'sd39088169) >>> 38;
    tb38 = ($signed(xa[37])*56'sd39088169 + $signed(xb[37])*56'sd63245986) >>> 38;
    dp38 = $signed(xa[37]) + $signed(ta38[W-1:0]) - $signed(W'(1)<<<24);
    d38  = (dp38 < 0) ? 1 : -1;
    xa[38] = xa[37] + (d38==1 ? W'(ta38) : -W'(ta38));
    xb[38] = xb[37] + (d38==1 ? W'(tb38) : -W'(tb38));
    pa[38] = pa[37] + (d38==1 ? W'(3*ta38) : -W'(3*ta38));
    pb[38] = pb[37] + (d38==1 ? W'(3*tb38) : -W'(3*tb38));
    // rung 39: x*phi^39 >> 39   literals F(38)=39088169  F(39)=63245986
    ta39 = ($signed(xa[38])*56'sd39088169 + $signed(xb[38])*56'sd63245986) >>> 39;
    tb39 = ($signed(xa[38])*56'sd63245986 + $signed(xb[38])*56'sd102334155) >>> 39;
    dp39 = $signed(xa[38]) + $signed(ta39[W-1:0]) - $signed(W'(1)<<<24);
    d39  = (dp39 < 0) ? 1 : -1;
    xa[39] = xa[38] + (d39==1 ? W'(ta39) : -W'(ta39));
    xb[39] = xb[38] + (d39==1 ? W'(tb39) : -W'(tb39));
    pa[39] = pa[38] + (d39==1 ? W'(3*ta39) : -W'(3*ta39));
    pb[39] = pb[38] + (d39==1 ? W'(3*tb39) : -W'(3*tb39));
    // rung 40: x*phi^40 >> 40   literals F(39)=63245986  F(40)=102334155
    ta40 = ($signed(xa[39])*56'sd63245986 + $signed(xb[39])*56'sd102334155) >>> 40;
    tb40 = ($signed(xa[39])*56'sd102334155 + $signed(xb[39])*56'sd165580141) >>> 40;
    dp40 = $signed(xa[39]) + $signed(ta40[W-1:0]) - $signed(W'(1)<<<24);
    d40  = (dp40 < 0) ? 1 : -1;
    xa[40] = xa[39] + (d40==1 ? W'(ta40) : -W'(ta40));
    xb[40] = xb[39] + (d40==1 ? W'(tb40) : -W'(tb40));
    pa[40] = pa[39] + (d40==1 ? W'(3*ta40) : -W'(3*ta40));
    pb[40] = pb[39] + (d40==1 ? W'(3*tb40) : -W'(3*tb40));
  end
  assign inv3a = pa[40]; assign inv3b = pb[40];
endmodule
`default_nettype wire
