// Golden add: (a,b)+(c,d)=(a+c,b+d). Two integer adds.
module golden_add #(
    parameter int W = 32
) (
    input  logic signed [W-1:0] a, b, c, d,
    output logic signed [W-1:0] ya, yb,
    output logic                ovf
);
    logic signed [W:0] sa, sb;
    assign sa = {a[W-1], a} + {c[W-1], c};
    assign sb = {b[W-1], b} + {d[W-1], d};
    assign ya = sa[W-1:0];
    assign yb = sb[W-1:0];
    assign ovf = (sa != {{1{ya[W-1]}}, ya}) || (sb != {{1{yb[W-1]}}, yb});
endmodule
