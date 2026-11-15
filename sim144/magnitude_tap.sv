`timescale 1ns/1ps
// magnitude_tap -- the MAGNITUDE view with its tap node BAKED AS A PARAMETER.
//
// WHY: magnitude_cpu takes TWO runtime node indices, so both operands of each golden_mul are
// variables and nothing folds -> MEASURED 48 DSP48E2 at NP=1. The 0-DSP property in this framework
// is CONDITIONAL on an operand being a compile-time constant (golden_qmul_lc with g5 baked: 0 DSP;
// golden_qmul with both variable: 64 DSP -- both measured this watch).
//
// So: fix ni to a parameter (the Q8 taps {0,58,61,119} -- the minimal tap, one per tick-loop).
// ca(NI,c)/cb(NI,c) then fold at elaboration and every partial product becomes a sign-select.
// Same alphabet self-cert, same 5 magnitude codes, no dialable ni.
`default_nettype none
module magnitude_tap #(parameter int W=32, parameter int NI=0) (
    input  var logic [6:0] nj,
    output var logic signed [W-1:0] dot_a, dot_b,
    output var logic [2:0] mag,
    output var logic in_alph);
  logic signed [15:0] mem [0:1079];
  initial $readmemh("machine_init.hex", mem);
  // the TAP's own coords are constants after elaboration
  function automatic logic signed [W-1:0] ka(input int c); ka = mem[NI*9 + 2*c];   endfunction
  function automatic logic signed [W-1:0] kb(input int c); kb = mem[NI*9 + 2*c+1]; endfunction
  function automatic logic signed [W-1:0] va(input logic [6:0] n, input int c); va = mem[n*9 + 2*c];   endfunction
  function automatic logic signed [W-1:0] vb(input logic [6:0] n, input int c); vb = mem[n*9 + 2*c+1]; endfunction

  logic signed [W-1:0] pa [0:3], pb [0:3];
  genvar c;
  generate for (c=0;c<4;c++) begin: gm
    golden_mul #(.W(W)) u (.a(ka(c)), .b(kb(c)), .c(va(nj,c)), .d(vb(nj,c)),
                           .ya(pa[c]), .yb(pb[c]), .ovf());
  end endgenerate
  assign dot_a = pa[0]+pa[1]+pa[2]+pa[3];
  assign dot_b = pb[0]+pb[1]+pb[2]+pb[3];
  always_comb begin
    in_alph = 1'b1;
    if      (dot_a==0  && dot_b==0)                          mag = 3'd0;
    else if ((dot_a==-2&&dot_b==2)||(dot_a==2&&dot_b==-2))   mag = 3'd1;
    else if ((dot_a==2 &&dot_b==0)||(dot_a==-2&&dot_b==0))   mag = 3'd2;
    else if ((dot_a==0 &&dot_b==2)||(dot_a==0&&dot_b==-2))   mag = 3'd3;
    else if ((dot_a==4 &&dot_b==0)||(dot_a==-4&&dot_b==0))   mag = 3'd4;
    else begin mag = 3'd7; in_alph = 1'b0; end
  end
endmodule
`default_nettype wire
