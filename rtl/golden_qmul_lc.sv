// Left-constant quaternion multiply: g5 (CONSTANT) * q (variable), g5 folded via params.
// Faithful copy of golden_qmul's product/add structure; p-operand hardcoded to g5.
//   g5 = (w=(0,-1), x=(-1,0), y=(1,-1), z=(0,0))
module golden_qmul_lc #(parameter int W=32)
  (input logic signed [8*W-1:0] q, output logic signed [8*W-1:0] r, output logic ovf);
  wire signed [W-1:0] qwa=q[0*W+:W],qwb=q[1*W+:W],qxa=q[2*W+:W],qxb=q[3*W+:W];
  wire signed [W-1:0] qya=q[4*W+:W],qyb=q[5*W+:W],qza=q[6*W+:W],qzb=q[7*W+:W];
  wire signed [W-1:0] m[0:15][0:1]; wire [15:0] mo;
  // g5.w=(0,-1)  g5.x=(-1,0)  g5.y=(1,-1)  g5.z=(0,0)
  golden_mul_cp #(W, 0,-1) u0 (qwa,qwb,m[0][0],m[0][1],mo[0]);   // w*qw
  golden_mul_cp #(W,-1, 0) u1 (qxa,qxb,m[1][0],m[1][1],mo[1]);   // x*qx
  golden_mul_cp #(W, 1,-1) u2 (qya,qyb,m[2][0],m[2][1],mo[2]);   // y*qy
  golden_mul_cp #(W, 0, 0) u3 (qza,qzb,m[3][0],m[3][1],mo[3]);   // z*qz
  golden_mul_cp #(W, 0,-1) u4 (qxa,qxb,m[4][0],m[4][1],mo[4]);
  golden_mul_cp #(W,-1, 0) u5 (qwa,qwb,m[5][0],m[5][1],mo[5]);
  golden_mul_cp #(W, 1,-1) u6 (qza,qzb,m[6][0],m[6][1],mo[6]);
  golden_mul_cp #(W, 0, 0) u7 (qya,qyb,m[7][0],m[7][1],mo[7]);
  golden_mul_cp #(W, 0,-1) u8 (qya,qyb,m[8][0],m[8][1],mo[8]);
  golden_mul_cp #(W,-1, 0) u9 (qza,qzb,m[9][0],m[9][1],mo[9]);
  golden_mul_cp #(W, 1,-1) u10(qwa,qwb,m[10][0],m[10][1],mo[10]);
  golden_mul_cp #(W, 0, 0) u11(qxa,qxb,m[11][0],m[11][1],mo[11]);
  golden_mul_cp #(W, 0,-1) u12(qza,qzb,m[12][0],m[12][1],mo[12]);
  golden_mul_cp #(W,-1, 0) u13(qya,qyb,m[13][0],m[13][1],mo[13]);
  golden_mul_cp #(W, 1,-1) u14(qxa,qxb,m[14][0],m[14][1],mo[14]);
  golden_mul_cp #(W, 0, 0) u15(qwa,qwb,m[15][0],m[15][1],mo[15]);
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
  assign ovf = |mo | |ao;
endmodule
