// Pipelined quaternion multiply. Same math as golden_qmul, split into 2 registered
// stages to break the long path: stage 1 = the 16 golden_muls; stage 2 = negations +
// the 12-add Hamilton tree. Latency = 2 cycles, registered output. Value-identical to
// golden_qmul delayed by 2.
module golden_qmul_p #(
    parameter int W = 16
) (
    input  logic                  clk,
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

    // ---- stage 1: the 16 products ----
    wire signed [W-1:0] m [0:15][0:1];
    wire [15:0] movf;
    golden_mul #(.W(W)) u_m00(.a(pwa),.b(pwb),.c(qwa),.d(qwb),.ya(m[ 0][0]),.yb(m[ 0][1]),.ovf(movf[ 0]));
    golden_mul #(.W(W)) u_m01(.a(pxa),.b(pxb),.c(qxa),.d(qxb),.ya(m[ 1][0]),.yb(m[ 1][1]),.ovf(movf[ 1]));
    golden_mul #(.W(W)) u_m02(.a(pya),.b(pyb),.c(qya),.d(qyb),.ya(m[ 2][0]),.yb(m[ 2][1]),.ovf(movf[ 2]));
    golden_mul #(.W(W)) u_m03(.a(pza),.b(pzb),.c(qza),.d(qzb),.ya(m[ 3][0]),.yb(m[ 3][1]),.ovf(movf[ 3]));
    golden_mul #(.W(W)) u_m04(.a(pwa),.b(pwb),.c(qxa),.d(qxb),.ya(m[ 4][0]),.yb(m[ 4][1]),.ovf(movf[ 4]));
    golden_mul #(.W(W)) u_m05(.a(pxa),.b(pxb),.c(qwa),.d(qwb),.ya(m[ 5][0]),.yb(m[ 5][1]),.ovf(movf[ 5]));
    golden_mul #(.W(W)) u_m06(.a(pya),.b(pyb),.c(qza),.d(qzb),.ya(m[ 6][0]),.yb(m[ 6][1]),.ovf(movf[ 6]));
    golden_mul #(.W(W)) u_m07(.a(pza),.b(pzb),.c(qya),.d(qyb),.ya(m[ 7][0]),.yb(m[ 7][1]),.ovf(movf[ 7]));
    golden_mul #(.W(W)) u_m08(.a(pwa),.b(pwb),.c(qya),.d(qyb),.ya(m[ 8][0]),.yb(m[ 8][1]),.ovf(movf[ 8]));
    golden_mul #(.W(W)) u_m09(.a(pxa),.b(pxb),.c(qza),.d(qzb),.ya(m[ 9][0]),.yb(m[ 9][1]),.ovf(movf[ 9]));
    golden_mul #(.W(W)) u_m10(.a(pya),.b(pyb),.c(qwa),.d(qwb),.ya(m[10][0]),.yb(m[10][1]),.ovf(movf[10]));
    golden_mul #(.W(W)) u_m11(.a(pza),.b(pzb),.c(qxa),.d(qxb),.ya(m[11][0]),.yb(m[11][1]),.ovf(movf[11]));
    golden_mul #(.W(W)) u_m12(.a(pwa),.b(pwb),.c(qza),.d(qzb),.ya(m[12][0]),.yb(m[12][1]),.ovf(movf[12]));
    golden_mul #(.W(W)) u_m13(.a(pxa),.b(pxb),.c(qya),.d(qyb),.ya(m[13][0]),.yb(m[13][1]),.ovf(movf[13]));
    golden_mul #(.W(W)) u_m14(.a(pya),.b(pyb),.c(qxa),.d(qxb),.ya(m[14][0]),.yb(m[14][1]),.ovf(movf[14]));
    golden_mul #(.W(W)) u_m15(.a(pza),.b(pzb),.c(qwa),.d(qwb),.ya(m[15][0]),.yb(m[15][1]),.ovf(movf[15]));

    // register the products + scales + mul-overflow
    logic signed [W-1:0] mr [0:15][0:1];
    logic [15:0] movf_r;
    logic signed [W-1:0] sp_r, sq_r;
    integer gi;
    always_ff @(posedge clk) begin
        for (gi=0; gi<16; gi=gi+1) begin mr[gi][0] <= m[gi][0]; mr[gi][1] <= m[gi][1]; end
        movf_r <= movf; sp_r <= sp; sq_r <= sq;
    end

    // ---- stage 2: negations + Hamilton add-tree ----
    wire signed [W-1:0] nx1a=-mr[1][0],  nx1b=-mr[1][1];
    wire signed [W-1:0] ny1a=-mr[2][0],  ny1b=-mr[2][1];
    wire signed [W-1:0] nz1a=-mr[3][0],  nz1b=-mr[3][1];
    wire signed [W-1:0] nzya=-mr[7][0],  nzyb=-mr[7][1];
    wire signed [W-1:0] nxza=-mr[9][0],  nxzb=-mr[9][1];
    wire signed [W-1:0] nyxa=-mr[14][0], nyxb=-mr[14][1];

    wire signed [W-1:0] t [0:11][0:1];
    wire [11:0] aovf;
    golden_add #(.W(W)) u_w0(.a(mr[0][0]),.b(mr[0][1]),.c(nx1a),.d(nx1b),.ya(t[0][0]),.yb(t[0][1]),.ovf(aovf[0]));
    golden_add #(.W(W)) u_w1(.a(t[0][0]),.b(t[0][1]),.c(ny1a),.d(ny1b),.ya(t[1][0]),.yb(t[1][1]),.ovf(aovf[1]));
    golden_add #(.W(W)) u_w2(.a(t[1][0]),.b(t[1][1]),.c(nz1a),.d(nz1b),.ya(t[2][0]),.yb(t[2][1]),.ovf(aovf[2]));
    golden_add #(.W(W)) u_x0(.a(mr[4][0]),.b(mr[4][1]),.c(mr[5][0]),.d(mr[5][1]),.ya(t[3][0]),.yb(t[3][1]),.ovf(aovf[3]));
    golden_add #(.W(W)) u_x1(.a(t[3][0]),.b(t[3][1]),.c(mr[6][0]),.d(mr[6][1]),.ya(t[4][0]),.yb(t[4][1]),.ovf(aovf[4]));
    golden_add #(.W(W)) u_x2(.a(t[4][0]),.b(t[4][1]),.c(nzya),.d(nzyb),.ya(t[5][0]),.yb(t[5][1]),.ovf(aovf[5]));
    golden_add #(.W(W)) u_y0(.a(mr[8][0]),.b(mr[8][1]),.c(nxza),.d(nxzb),.ya(t[6][0]),.yb(t[6][1]),.ovf(aovf[6]));
    golden_add #(.W(W)) u_y1(.a(t[6][0]),.b(t[6][1]),.c(mr[10][0]),.d(mr[10][1]),.ya(t[7][0]),.yb(t[7][1]),.ovf(aovf[7]));
    golden_add #(.W(W)) u_y2(.a(t[7][0]),.b(t[7][1]),.c(mr[11][0]),.d(mr[11][1]),.ya(t[8][0]),.yb(t[8][1]),.ovf(aovf[8]));
    golden_add #(.W(W)) u_z0(.a(mr[12][0]),.b(mr[12][1]),.c(mr[13][0]),.d(mr[13][1]),.ya(t[9][0]),.yb(t[9][1]),.ovf(aovf[9]));
    golden_add #(.W(W)) u_z1(.a(t[9][0]),.b(t[9][1]),.c(nyxa),.d(nyxb),.ya(t[10][0]),.yb(t[10][1]),.ovf(aovf[10]));
    golden_add #(.W(W)) u_z2(.a(t[10][0]),.b(t[10][1]),.c(mr[15][0]),.d(mr[15][1]),.ya(t[11][0]),.yb(t[11][1]),.ovf(aovf[11]));

    wire signed [8*W-1:0] r_c;
    assign r_c[0*W+:W]=t[2][0];  assign r_c[1*W+:W]=t[2][1];
    assign r_c[2*W+:W]=t[5][0];  assign r_c[3*W+:W]=t[5][1];
    assign r_c[4*W+:W]=t[8][0];  assign r_c[5*W+:W]=t[8][1];
    assign r_c[6*W+:W]=t[11][0]; assign r_c[7*W+:W]=t[11][1];

    wire signed [W:0] ssum = {sp_r[W-1], sp_r} + {sq_r[W-1], sq_r};
    wire signed [W-1:0] sr_c = ssum[W-1:0];
    wire ovf_c = |movf_r | |aovf | (ssum != {{1{sr_c[W-1]}}, sr_c});

    // register the stage-2 result
    always_ff @(posedge clk) begin r <= r_c; sr <= sr_c; ovf <= ovf_c; end
endmodule
