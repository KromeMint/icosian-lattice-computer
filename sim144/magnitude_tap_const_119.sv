`timescale 1ns/1ps
// GENERATED — magnitude tap with node 119's FOUR Z[phi] pairs baked as LITERAL PARAMETERS.
// MEASURED LESSON (022?Z): a constant INDEX into a $readmemh array does NOT fold (48 DSP survived
// at NI=0 and NI=58, identical). 0-DSP needs a LITERAL PARAMETER multiplicand, which is how
// golden_qmul_lc carries g5: golden_mul_cp #(W, CA, CB) with integers in the source.
// node 119 coords: [(2, 0), (0, 0), (0, 0), (0, 0)]
`default_nettype none
module magnitude_tap_const_119 #(parameter int W=32) (
    input  var logic [6:0] nj,
    output var logic signed [W-1:0] dot_a, dot_b,
    output var logic [2:0] mag,
    output var logic in_alph);
  logic signed [15:0] mem [0:1079];
  initial $readmemh("machine_init.hex", mem);
  function automatic logic signed [W-1:0] va(input logic [6:0] n, input int c); va = mem[n*9 + 2*c];   endfunction
  function automatic logic signed [W-1:0] vb(input logic [6:0] n, input int c); vb = mem[n*9 + 2*c+1]; endfunction
  logic signed [W-1:0] pa [0:3], pb [0:3];
  generate
    golden_mul_cp #(.W(W), .CA(2), .CB(0)) u0 (.x(va(nj,0)), .y(vb(nj,0)), .ya(pa[0]), .yb(pb[0]), .ovf());
    golden_mul_cp #(.W(W), .CA(0), .CB(0)) u1 (.x(va(nj,1)), .y(vb(nj,1)), .ya(pa[1]), .yb(pb[1]), .ovf());
    golden_mul_cp #(.W(W), .CA(0), .CB(0)) u2 (.x(va(nj,2)), .y(vb(nj,2)), .ya(pa[2]), .yb(pb[2]), .ovf());
    golden_mul_cp #(.W(W), .CA(0), .CB(0)) u3 (.x(va(nj,3)), .y(vb(nj,3)), .ya(pa[3]), .yb(pb[3]), .ovf());
  endgenerate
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
