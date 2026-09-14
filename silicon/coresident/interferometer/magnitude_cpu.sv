`timescale 1ns/1ps
// magnitude_cpu -- the fifth view of the carrier: the native MAGNITUDE / Born engine (HOW MUCH).
// A constant-value mesh: for two carrier nodes i,j it computes the EXACT golden overlap 4*Re<U_i,U_j>
// = sum_c (comp_c(i) . comp_c(j)) in Z[phi] (four golden muls, exact, 0 DSP-of-the-value), and
// classifies it into the fixed golden alphabet. Re<U,U>=1 on every node (norm self-cert); every overlap
// must land in {+-1, +-phi/2, +-1/2, +-1/(2phi), 0} (alphabet self-cert -> in_alph sticky). The Born
// magnitude |<U_i,U_j>|^2 is the constant reported per (i,j); dialing j = C^k(i) (the lag) TUNES which
// constant the mesh reports. Raw overlap is carried as the golden pair (dot_a,dot_b) = 4*Re (integer Z[phi]).
//   raw-dot -> magnitude code:  (0,0)->0  (+-2,+-2 cross)->1/(4phi^2)  (+-2,0)->1/4  (0,+-2)->phi^2/4  (+-4,0)->1
module magnitude_cpu #(parameter int W=32) (
    input  logic [6:0] ni, nj,
    output logic signed [W-1:0] dot_a, dot_b,   // 4*Re<U_i,U_j> as a golden pair (a + b*phi)
    output logic [2:0] mag,                     // magnitude code 0..4  (0, 1/(4phi^2), 1/4, phi^2/4, 1)
    output logic       in_alph                  // 1 = overlap is in the golden alphabet (self-cert)
);
    logic signed [15:0] mem [0:1079];           // 120 nodes x 9 tokens (8 golden coords + norm marker)
    initial $readmemh("machine_init.hex", mem);
    function automatic logic signed [W-1:0] ca(input logic [6:0] n, input int c); ca = mem[n*9 + 2*c];   endfunction
    function automatic logic signed [W-1:0] cb(input logic [6:0] n, input int c); cb = mem[n*9 + 2*c+1]; endfunction

    logic signed [W-1:0] pa [0:3], pb [0:3];
    genvar c;
    generate for (c=0;c<4;c++) begin: gm
        golden_mul #(.W(W)) u (.a(ca(ni,c)), .b(cb(ni,c)), .c(ca(nj,c)), .d(cb(nj,c)),
                               .ya(pa[c]), .yb(pb[c]), .ovf());
    end endgenerate
    assign dot_a = pa[0]+pa[1]+pa[2]+pa[3];      // golden add = componentwise sum
    assign dot_b = pb[0]+pb[1]+pb[2]+pb[3];

    always_comb begin
        in_alph = 1'b1;
        if      (dot_a==0  && dot_b==0)                          mag = 3'd0;   // 0
        else if ((dot_a==-2&&dot_b==2)||(dot_a==2&&dot_b==-2))   mag = 3'd1;   // 1/(4phi^2)
        else if ((dot_a==2 &&dot_b==0)||(dot_a==-2&&dot_b==0))   mag = 3'd2;   // 1/4
        else if ((dot_a==0 &&dot_b==2)||(dot_a==0&&dot_b==-2))   mag = 3'd3;   // phi^2/4
        else if ((dot_a==4 &&dot_b==0)||(dot_a==-4&&dot_b==0))   mag = 3'd4;   // 1
        else begin mag = 3'd7; in_alph = 1'b0; end                            // OUT OF ALPHABET -> sticky
    end
endmodule
