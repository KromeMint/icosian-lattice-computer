`timescale 1ns/1ps
// conjugation_cpu -- the framework's DISTINGUISHED chiral sector: the magnitude-preserving rotations.
// A single selectable knob g drives the two-sided op q -> g*q*g^-1 (LEFT by g AND RIGHT by g^-1 together).
// These are the inner automorphisms of 2I -- exactly 60 of them (= |2I|/center = A5, the icosahedral
// rotation group) -- and they FIX the real part of every carrier node (proven in gen_chiral.py: rom_conj.hex
// is asserted to fix Re and to have 60 distinct members). So this engine is a norm/Born-invariant rotation:
// it moves the vector part (SO(3) on the 3-sphere's tangent) while the scalar -- the magnitude witness --
// is conserved by construction. The parity mirror of "rotate by g" is "rotate by g^-1" (conj_{g^-1}); the
// two are inverse rotations and compose to identity (conj_a . conj_b = conj_{ab}).
//   data lives in the geometry (a store transported by the rotation); self-certifying; recall = rotate back.
module conjugation_cpu #(parameter int DW=8) (
    input  logic clk, rst,
    input  logic [1:0] mode,                 // 0 IDLE, 1 WRITE, 2 ROTATE (conjugate by g)
    input  logic we,
    input  logic [6:0] waddr,
    input  logic [DW-1:0] wdata,
    input  logic [6:0] g,                    // the A5 rotation (any of g's two lifts gives the same conj)
    input  logic [6:0] raddr,
    output logic [DW-1:0] rdata,
    output logic in_alph                      // geometry self-cert (transported node is a valid golden vertex)
);
    localparam int IDLE=0, WRITE=1, ROT=2;
    logic [6:0] CJ [0:14399];                 // CJ[g*120+x] = g*x*g^-1
    logic [6:0] INV[0:119];
    initial begin $readmemh("rom_conj.hex", CJ); $readmemh("rom_inv.hex", INV); end
    wire [6:0] ig = INV[g];

    logic [DW-1:0] word [0:119];
    genvar m;
    generate for (m=0; m<120; m=m+1) begin : store
        // pull-form: preimage of m under conj_g is conj_{g^-1}(m) = CJ[g^-1][m]
        wire [13:0] src = ig*14'd120 + 14'(m);
        always_ff @(posedge clk) begin
            if (rst)                               word[m] <= '0;
            else if (mode==WRITE) begin
                if (we && waddr==m[6:0])           word[m] <= wdata;
            end
            else if (mode==ROT)                    word[m] <= word[ CJ[src] ];   // q -> g*q*g^-1
        end
    end endgenerate
    assign rdata = word[raddr];

    wire [13:0] paddr = g*14'd120 + {7'd0,raddr};
    magnitude_cpu #(.W(32)) u_mag (.ni(raddr), .nj(CJ[paddr]), .dot_a(), .dot_b(), .mag(), .in_alph(in_alph));
endmodule
