`timescale 1ns/1ps
// chiral_cpu -- the LEFT engine and the RIGHT engine, co-resident on ONE carrier store.
// The carrier (unit quaternions, S^3) carries TWO independent commuting actions: SO(4)=SU(2)_L x SU(2)_R.
//   LEFT  step:  q -> gL * q     (multiply on the left  by a SELECTABLE generator gL)
//   RIGHT step:  q -> q  * gR     (multiply on the right by a SELECTABLE generator gR)
// The ordinary carrier tick C = G5*q*G6 is exactly the DIAGONAL: one LEFT step by G5 + one RIGHT step by
// G6. With the tick's own generators (ord 5, ord 6, coprime) the 2D (left,right) torus is 30 cells and the
// diagonal already covers it (CRT). The NEW dof is programmability: gL,gR range over the group, opening the
// full 7200 two-sided operations q->gL*q*gR (=120^2/2) -- a left-frame x right-frame the diagonal can't reach.
// Data lives IN the geometry (a word-store transported by the two engines); no addressing, self-certifying.
//   defaults gL=7'd1 (G5), gR=7'd87 (G6) -> a LEFT+RIGHT pair reproduces the ordinary tick / memory_top.
module chiral_cpu #(parameter int DW=8) (
    input  logic clk, rst,
    input  logic [1:0] mode,                 // 0 IDLE, 1 WRITE, 2 LEFT-step, 3 RIGHT-step
    input  logic we,
    input  logic [6:0] waddr,                // node to inject at (WRITE)
    input  logic [DW-1:0] wdata,
    input  logic [6:0] gL, gR,               // SELECTED left / right generators (nodes)
    input  logic [6:0] raddr,                // read node
    output logic [DW-1:0] rdata,
    output logic [7:0] la, ra,               // LEFT / RIGHT step counts (2D chiral torus coordinates)
    output logic in_alph                     // dual self-cert: BOTH engine geometries in golden alphabet
);
    localparam int IDLE=0, WRITE=1, LSTEP=2, RSTEP=3;
    logic [6:0] LM [0:14399];                // LM[g*120+x] = g*x   (left-multiply table)
    logic [6:0] RM [0:14399];                // RM[h*120+x] = x*h   (right-multiply table)
    logic [6:0] INV[0:119];                  // group inverse: INV[g] = g^-1
    initial begin
        $readmemh("rom_leftmul.hex",  LM);
        $readmemh("rom_rightmul.hex", RM);
        $readmemh("rom_inv.hex",      INV);
    end
    // pull-form transport: new word[m] = old word[preimage]. For LEFT step by gL the preimage of m is
    // (gL^-1)*m = LM[INV[gL]*120+m]; for RIGHT step by gR it is m*(gR^-1) = RM[INV[gR]*120+m].
    wire [6:0] igL = INV[gL], igR = INV[gR];

    logic [DW-1:0] word [0:119];
    genvar g;
    generate for (g=0; g<120; g=g+1) begin : store
        wire [13:0] lsrc = igL*14'd120 + 14'(g);    // left-step source node index into LM
        wire [13:0] rsrc = igR*14'd120 + 14'(g);    // right-step source node index into RM
        always_ff @(posedge clk) begin
            if (rst)                                   word[g] <= '0;
            else if (mode==WRITE) begin
                if (we && waddr==g[6:0])               word[g] <= wdata;      // INJECT
            end
            else if (mode==LSTEP)                      word[g] <= word[ LM[lsrc] ];  // q -> gL*q
            else if (mode==RSTEP)                      word[g] <= word[ RM[rsrc] ];  // q -> q*gR
            // IDLE: hold
        end
    end endgenerate
    assign rdata = word[raddr];

    // independent lag counters = the (left,right) torus position (observability; interpret mod ord(gL),ord(gR))
    always_ff @(posedge clk) begin
        if (rst) begin la<=0; ra<=0; end
        else begin
            if (mode==LSTEP) la <= la + 8'd1;
            if (mode==RSTEP) ra <= ra + 8'd1;
        end
    end

    // dual self-cert: the LEFT-engine geometry <node, gL*node> and RIGHT-engine geometry <node, node*gR>
    // must both stay in the native golden overlap alphabet (independent proofs the two frames are intact).
    wire [13:0] lpaddr = gL*14'd120 + {7'd0,raddr};
    wire [13:0] rpaddr = gR*14'd120 + {7'd0,raddr};
    wire [6:0] lpartner = LM[lpaddr];              // gL*node
    wire [6:0] rpartner = RM[rpaddr];              // node*gR
    wire alL, alR;
    magnitude_cpu #(.W(32)) uL (.ni(raddr), .nj(lpartner), .dot_a(), .dot_b(), .mag(), .in_alph(alL));
    magnitude_cpu #(.W(32)) uR (.ni(raddr), .nj(rpartner), .dot_a(), .dot_b(), .mag(), .in_alph(alR));
    assign in_alph = alL & alR;
endmodule
