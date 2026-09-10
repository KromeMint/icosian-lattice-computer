// Golden mul: (a,b)·(c,d)=(ac+bd, ad+bc+bd). Four int-mult, three int-add.
// Oracle: Lattice_Machine_emulator.py gmul.
module golden_mul #(
    parameter int W = 32
) (
    input  logic signed [W-1:0] a, b, c, d,
    output logic signed [W-1:0] ya, yb,
    output logic                ovf
);
    logic signed [2*W-1:0] ax, bx, cx, dx, ac, ad, bc, bd, t0, t1, t2;
    assign ax = a;
    assign bx = b;
    assign cx = c;
    assign dx = d;
    assign ac = ax * cx;
    assign ad = ax * dx;
    assign bc = bx * cx;
    assign bd = bx * dx;
    assign t0 = ac + bd;
    assign t1 = ad + bc;
    assign t2 = t1 + bd;
    assign ya = t0[W-1:0];
    assign yb = t2[W-1:0];
    assign ovf = (t0 != {{(W){ya[W-1]}}, ya}) || (t2 != {{(W){yb[W-1]}}, yb});
endmodule
