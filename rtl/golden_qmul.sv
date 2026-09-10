// Quaternion multiply on four golden pairs. Scale s_r = s_p + s_q.
// w = w1w2 - x1x2 - y1y2 - z1z2
// x = w1x2 + x1w2 + y1z2 - z1y2
// y = w1y2 - x1z2 + y1w2 + z1x2
// z = w1z2 + x1y2 - y1x2 + z1w2
module golden_qmul #(
    parameter int W = 32
) (
    input  logic signed [8*W-1:0] p,
    input  logic signed [W-1:0]   sp,
    input  logic signed [8*W-1:0] q,
    input  logic signed [W-1:0]   sq,
    output logic signed [8*W-1:0] r,
    output logic signed [W-1:0]   sr,
    output logic                  ovf
);
    wire signed [W-1:0] pwa=p[0*W+:W], pwb=p[1*W+:W];
    wire signed [W-1:0] pxa=p[2*W+:W], pxb=p[3*W+:W];
    wire signed [W-1:0] pya=p[4*W+:W], pyb=p[5*W+:W];
    wire signed [W-1:0] pza=p[6*W+:W], pzb=p[7*W+:W];
    wire signed [W-1:0] qwa=q[0*W+:W], qwb=q[1*W+:W];
    wire signed [W-1:0] qxa=q[2*W+:W], qxb=q[3*W+:W];
    wire signed [W-1:0] qya=q[4*W+:W], qyb=q[5*W+:W];
    wire signed [W-1:0] qza=q[6*W+:W], qzb=q[7*W+:W];

    wire signed [W-1:0] m[0:15][0:1];
    wire [15:0] movf;
    golden_mul #(.W(W)) u_m00(.a(pwa),.b(pwb),.c(qwa),.d(qwb),.ya(m[ 0][0]),.yb(m[ 0][1]),.ovf(movf[ 0])); // w1w2
    golden_mul #(.W(W)) u_m01(.a(pxa),.b(pxb),.c(qxa),.d(qxb),.ya(m[ 1][0]),.yb(m[ 1][1]),.ovf(movf[ 1])); // x1x2
    golden_mul #(.W(W)) u_m02(.a(pya),.b(pyb),.c(qya),.d(qyb),.ya(m[ 2][0]),.yb(m[ 2][1]),.ovf(movf[ 2])); // y1y2
    golden_mul #(.W(W)) u_m03(.a(pza),.b(pzb),.c(qza),.d(qzb),.ya(m[ 3][0]),.yb(m[ 3][1]),.ovf(movf[ 3])); // z1z2
    golden_mul #(.W(W)) u_m04(.a(pwa),.b(pwb),.c(qxa),.d(qxb),.ya(m[ 4][0]),.yb(m[ 4][1]),.ovf(movf[ 4])); // w1x2
    golden_mul #(.W(W)) u_m05(.a(pxa),.b(pxb),.c(qwa),.d(qwb),.ya(m[ 5][0]),.yb(m[ 5][1]),.ovf(movf[ 5])); // x1w2
    golden_mul #(.W(W)) u_m06(.a(pya),.b(pyb),.c(qza),.d(qzb),.ya(m[ 6][0]),.yb(m[ 6][1]),.ovf(movf[ 6])); // y1z2
    golden_mul #(.W(W)) u_m07(.a(pza),.b(pzb),.c(qya),.d(qyb),.ya(m[ 7][0]),.yb(m[ 7][1]),.ovf(movf[ 7])); // z1y2
    golden_mul #(.W(W)) u_m08(.a(pwa),.b(pwb),.c(qya),.d(qyb),.ya(m[ 8][0]),.yb(m[ 8][1]),.ovf(movf[ 8])); // w1y2
    golden_mul #(.W(W)) u_m09(.a(pxa),.b(pxb),.c(qza),.d(qzb),.ya(m[ 9][0]),.yb(m[ 9][1]),.ovf(movf[ 9])); // x1z2
    golden_mul #(.W(W)) u_m10(.a(pya),.b(pyb),.c(qwa),.d(qwb),.ya(m[10][0]),.yb(m[10][1]),.ovf(movf[10])); // y1w2
    golden_mul #(.W(W)) u_m11(.a(pza),.b(pzb),.c(qxa),.d(qxb),.ya(m[11][0]),.yb(m[11][1]),.ovf(movf[11])); // z1x2
    golden_mul #(.W(W)) u_m12(.a(pwa),.b(pwb),.c(qza),.d(qzb),.ya(m[12][0]),.yb(m[12][1]),.ovf(movf[12])); // w1z2
    golden_mul #(.W(W)) u_m13(.a(pxa),.b(pxb),.c(qya),.d(qyb),.ya(m[13][0]),.yb(m[13][1]),.ovf(movf[13])); // x1y2
    golden_mul #(.W(W)) u_m14(.a(pya),.b(pyb),.c(qxa),.d(qxb),.ya(m[14][0]),.yb(m[14][1]),.ovf(movf[14])); // y1x2
    golden_mul #(.W(W)) u_m15(.a(pza),.b(pzb),.c(qwa),.d(qwb),.ya(m[15][0]),.yb(m[15][1]),.ovf(movf[15])); // z1w2

    wire signed [W-1:0] nx1a=-m[1][0], nx1b=-m[1][1];
    wire signed [W-1:0] ny1a=-m[2][0], ny1b=-m[2][1];
    wire signed [W-1:0] nz1a=-m[3][0], nz1b=-m[3][1];
    wire signed [W-1:0] nzya=-m[7][0], nzyb=-m[7][1];
    wire signed [W-1:0] nxza=-m[9][0], nxzb=-m[9][1];
    wire signed [W-1:0] nyxa=-m[14][0], nyxb=-m[14][1];

    wire signed [W-1:0] t[0:11][0:1];
    wire [11:0] aovf;
    // w = w1w2 + (-x1x2) + (-y1y2) + (-z1z2)
    golden_add #(.W(W)) u_w0(.a(m[0][0]),.b(m[0][1]),.c(nx1a),.d(nx1b),.ya(t[0][0]),.yb(t[0][1]),.ovf(aovf[0]));
    golden_add #(.W(W)) u_w1(.a(t[0][0]),.b(t[0][1]),.c(ny1a),.d(ny1b),.ya(t[1][0]),.yb(t[1][1]),.ovf(aovf[1]));
    golden_add #(.W(W)) u_w2(.a(t[1][0]),.b(t[1][1]),.c(nz1a),.d(nz1b),.ya(t[2][0]),.yb(t[2][1]),.ovf(aovf[2]));
    // x = w1x2 + x1w2 + y1z2 + (-z1y2)
    golden_add #(.W(W)) u_x0(.a(m[4][0]),.b(m[4][1]),.c(m[5][0]),.d(m[5][1]),.ya(t[3][0]),.yb(t[3][1]),.ovf(aovf[3]));
    golden_add #(.W(W)) u_x1(.a(t[3][0]),.b(t[3][1]),.c(m[6][0]),.d(m[6][1]),.ya(t[4][0]),.yb(t[4][1]),.ovf(aovf[4]));
    golden_add #(.W(W)) u_x2(.a(t[4][0]),.b(t[4][1]),.c(nzya),.d(nzyb),.ya(t[5][0]),.yb(t[5][1]),.ovf(aovf[5]));
    // y = w1y2 + (-x1z2) + y1w2 + z1x2
    golden_add #(.W(W)) u_y0(.a(m[8][0]),.b(m[8][1]),.c(nxza),.d(nxzb),.ya(t[6][0]),.yb(t[6][1]),.ovf(aovf[6]));
    golden_add #(.W(W)) u_y1(.a(t[6][0]),.b(t[6][1]),.c(m[10][0]),.d(m[10][1]),.ya(t[7][0]),.yb(t[7][1]),.ovf(aovf[7]));
    golden_add #(.W(W)) u_y2(.a(t[7][0]),.b(t[7][1]),.c(m[11][0]),.d(m[11][1]),.ya(t[8][0]),.yb(t[8][1]),.ovf(aovf[8]));
    // z = w1z2 + x1y2 + (-y1x2) + z1w2
    golden_add #(.W(W)) u_z0(.a(m[12][0]),.b(m[12][1]),.c(m[13][0]),.d(m[13][1]),.ya(t[9][0]),.yb(t[9][1]),.ovf(aovf[9]));
    golden_add #(.W(W)) u_z1(.a(t[9][0]),.b(t[9][1]),.c(nyxa),.d(nyxb),.ya(t[10][0]),.yb(t[10][1]),.ovf(aovf[10]));
    golden_add #(.W(W)) u_z2(.a(t[10][0]),.b(t[10][1]),.c(m[15][0]),.d(m[15][1]),.ya(t[11][0]),.yb(t[11][1]),.ovf(aovf[11]));

    assign r[0*W+:W]=t[2][0];  assign r[1*W+:W]=t[2][1];
    assign r[2*W+:W]=t[5][0];  assign r[3*W+:W]=t[5][1];
    assign r[4*W+:W]=t[8][0];  assign r[5*W+:W]=t[8][1];
    assign r[6*W+:W]=t[11][0]; assign r[7*W+:W]=t[11][1];

    logic signed [W:0] ssum;
    assign ssum = {sp[W-1], sp} + {sq[W-1], sq};
    assign sr   = ssum[W-1:0];
    assign ovf  = |movf | |aovf | (ssum != {{1{sr[W-1]}}, sr});
endmodule
