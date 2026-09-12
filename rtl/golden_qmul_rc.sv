// Right-constant quaternion multiply: p (variable) * g6 (CONSTANT), g6 folded via params.
// golden_mul is symmetric in the two operands, so golden_mul_cp #(g6_comp)(p_comp) = p_comp * g6_comp.
module golden_qmul_rc #(parameter int W=32)
  (input logic signed [8*W-1:0] p, output logic signed [8*W-1:0] r, output logic ovf);
  wire signed [W-1:0] pwa=p[0*W+:W],pwb=p[1*W+:W],pxa=p[2*W+:W],pxb=p[3*W+:W];
  wire signed [W-1:0] pya=p[4*W+:W],pyb=p[5*W+:W],pza=p[6*W+:W],pzb=p[7*W+:W];
  wire signed [W-1:0] m[0:15][0:1]; wire [15:0] mo;
  // g6.w=(1,0) g6.x=(0,-1) g6.y=(0,0) g6.z=(1,-1); const param = the q-side (g6) component
  golden_mul_cp #(W, 1, 0) u0 (pwa,pwb,m[0][0],m[0][1],mo[0]);   // pw*g6.w
  golden_mul_cp #(W, 0,-1) u1 (pxa,pxb,m[1][0],m[1][1],mo[1]);   // px*g6.x
  golden_mul_cp #(W, 0, 0) u2 (pya,pyb,m[2][0],m[2][1],mo[2]);   // py*g6.y
  golden_mul_cp #(W, 1,-1) u3 (pza,pzb,m[3][0],m[3][1],mo[3]);   // pz*g6.z
  golden_mul_cp #(W, 0,-1) u4 (pwa,pwb,m[4][0],m[4][1],mo[4]);   // pw*g6.x
  golden_mul_cp #(W, 1, 0) u5 (pxa,pxb,m[5][0],m[5][1],mo[5]);   // px*g6.w
  golden_mul_cp #(W, 1,-1) u6 (pya,pyb,m[6][0],m[6][1],mo[6]);   // py*g6.z
  golden_mul_cp #(W, 0, 0) u7 (pza,pzb,m[7][0],m[7][1],mo[7]);   // pz*g6.y
  golden_mul_cp #(W, 0, 0) u8 (pwa,pwb,m[8][0],m[8][1],mo[8]);   // pw*g6.y
  golden_mul_cp #(W, 1,-1) u9 (pxa,pxb,m[9][0],m[9][1],mo[9]);   // px*g6.z
  golden_mul_cp #(W, 1, 0) u10(pya,pyb,m[10][0],m[10][1],mo[10]);// py*g6.w
  golden_mul_cp #(W, 0,-1) u11(pza,pzb,m[11][0],m[11][1],mo[11]);// pz*g6.x
  golden_mul_cp #(W, 1,-1) u12(pwa,pwb,m[12][0],m[12][1],mo[12]);// pw*g6.z
  golden_mul_cp #(W, 0, 0) u13(pxa,pxb,m[13][0],m[13][1],mo[13]);// px*g6.y
  golden_mul_cp #(W, 0,-1) u14(pya,pyb,m[14][0],m[14][1],mo[14]);// py*g6.x
  golden_mul_cp #(W, 1, 0) u15(pza,pzb,m[15][0],m[15][1],mo[15]);// pz*g6.w
  wire signed [W-1:0] t[0:11][0:1]; wire [11:0] ao;
  golden_add #(W) w0(m[0][0],m[0][1],-m[1][0],-m[1][1],t[0][0],t[0][1],ao[0]);
  golden_add #(W) w1(t[0][0],t[0][1],-m[2][0],-m[2][1],t[1][0],t[1][1],ao[1]);
  golden_add #(W) w2(t[1][0],t[1][1],-m[3][0],-m[3][1],t[2][0],t[2][1],ao[2]);
  golden_add #(W) x0(m[4][0],m[4][1],m[5][0],m[5][1],t[3][0],t[3][1],ao[3]);
  golden_add #(W) x1(t[3][0],t[3][1],m[6][0],m[6][1],t[4][0],t[4][1],ao[4]);
  golden_add #(W) x2(t[4][0],t[4][1],-m[7][0],-m[7][1],t[5][0],t[5][1],ao[5]);
  golden_add #(W) y0(m[8][0],m[8][1],-m[9][0],-m[9][1],t[6][0],t[6][1],ao[6]);
  golden_add #(W) y1(t[6][0],t[6][1],m[10][0],m[10][1],t[7][0],t[7][1],ao[7]);
  golden_add #(W) y2(t[7][0],t[7][1],m[11][0],m[11][1],t[8][0],t[8][1],ao[8]);
  golden_add #(W) z0(m[12][0],m[12][1],m[13][0],m[13][1],t[9][0],t[9][1],ao[9]);
  golden_add #(W) z1(t[9][0],t[9][1],-m[14][0],-m[14][1],t[10][0],t[10][1],ao[10]);
  golden_add #(W) z2(t[10][0],t[10][1],m[15][0],m[15][1],t[11][0],t[11][1],ao[11]);
  assign r[0*W+:W]=t[2][0];assign r[1*W+:W]=t[2][1];assign r[2*W+:W]=t[5][0];assign r[3*W+:W]=t[5][1];
  assign r[4*W+:W]=t[8][0];assign r[5*W+:W]=t[8][1];assign r[6*W+:W]=t[11][0];assign r[7*W+:W]=t[11][1];
  assign ovf=|mo | |ao;
endmodule
