`timescale 1ns/1ps
// Exact ℚ(√5) ledger solver for x^2 = p*x + q  (p,q integer, ledger pre-reduced).
// Works in X = 2x so everything stays INTEGER golden pairs; report x = X/2.
//   D = p^2 + 4q
//   D = m^2         -> rational roots  X = p +- m,           b = 0
//   D = 5 k^2       -> golden roots    X = (p -+ k, +- 2k)   (X1 = Galois conj of X0)
//   D < 0           -> OPEN (malformed, e.g. x^2 = -1)
//   else            -> NO exact representation (root in another field, e.g. sqrt2)
// On-chip exact verify: X^2 == 2p*X + 4q in Z[phi] (golden_mul semantics). No float, 0 DSP-critical.
module exact_solver #(parameter int W = 16, parameter int DW = 40) (
    input  logic signed [W-1:0]   p, q,
    output logic [1:0]            status,      // 0=RATIONAL 1=GOLDEN 2=NOREP 3=OPEN
    output logic signed [W+2:0]  X0a, X0b,     // root0 as X=2x integer golden pair (x=X/2)
    output logic signed [W+2:0]  X1a, X1b,     // root1 = the fold-image (second foot)
    output logic                 valid         // on-chip exact verify of root0
);
    localparam [1:0] RATIONAL=2'd0, GOLDEN=2'd1, NOREP=2'd2, OPEN=2'd3;

    logic signed [DW-1:0] D;
    assign D = $signed(p)*$signed(p) + 40'sd4*$signed(q);

    // isqrt of D and of D/5 (only meaningful when D>=0)
    logic [DW-1:0] Du, D5u;
    logic signed [DW-1:0] D5, rem5;
    assign Du   = D[DW-1] ? '0 : D[DW-1:0];
    assign D5   = D / 40'sd5;
    assign rem5 = D % 40'sd5;
    assign D5u  = (D[DW-1] || rem5!=0) ? '0 : D5[DW-1:0];

    logic [DW/2-1:0] m, k;
    logic perfM, perfK;
    isqrt #(.N(DW)) u_m (.x(Du),  .root(m), .perfect(perfM));
    isqrt #(.N(DW)) u_k (.x(D5u), .root(k), .perfect(perfK));

    logic golden_ok;
    assign golden_ok = (!D[DW-1]) && (rem5==0) && perfK && (D5u!=0 || D==0 ? 1'b1 : 1'b1);

    // classify + roots
    logic signed [W+2:0] ms, ks, ps;
    assign ms = $signed({1'b0,m[W+2:0]});
    assign ks = $signed({1'b0,k[W+2:0]});
    assign ps = p;
    always_comb begin
        if (D[DW-1]) begin
            status=OPEN;  X0a='0;X0b='0;X1a='0;X1b='0;
        end else if (perfM) begin
            status=RATIONAL;
            X0a = ps - ms; X0b = '0;      // x=(p-m)/2
            X1a = ps + ms; X1b = '0;      // x=(p+m)/2
        end else if (rem5==0 && perfK) begin
            status=GOLDEN;
            X0a = ps - ks; X0b =  (ks<<<1);   // x=(p-k)/2 + k*phi
            X1a = ps + ks; X1b = -(ks<<<1);   // Galois conjugate = second foot
        end else begin
            status=NOREP; X0a='0;X0b='0;X1a='0;X1b='0;
        end
    end

    // ---- on-chip EXACT verify of root0: X0^2 == 2p*X0 + 4q  (golden_mul semantics) ----
    logic signed [2*(W+3):0] sq_a, sq_b, lin_a, lin_b, imb_a, imb_b;
    assign sq_a  = X0a*X0a + X0b*X0b;              // ac+bd
    assign sq_b  = 2*X0a*X0b + X0b*X0b;            // ad+bc+bd
    assign lin_a = 2*$signed(p)*X0a;
    assign lin_b = 2*$signed(p)*X0b;
    assign imb_a = sq_a - lin_a - 4*$signed(q);
    assign imb_b = sq_b - lin_b;
    assign valid = (status==RATIONAL || status==GOLDEN) && (imb_a==0) && (imb_b==0);
endmodule
