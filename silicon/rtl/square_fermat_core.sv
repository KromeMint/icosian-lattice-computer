`timescale 1ns/1ps
// NATIVE SQUARE / FERMAT factoring engine — tick-native, 0 multiply / 0 divide anywhere.
// "Perfect square = fold-degenerate" turned into fabric: n = a^2 - b^2 = (a-b)(a+b). Search a from ceil(sqrt n)
// upward; when r = a^2 - n is a perfect square b^2, factor found. Both moving parts are pure ADD + SHIFT:
//   a-counter : r_{a+1} = r_a + (2a+1)          -- add + <<1
//   sqr-detect: advance s while (s+1)^2 <= r via s2 += (2s+1); r is square  <=>  s2 == r
// Even setup is multiplier-free: a bit-serial NON-RESTORING isqrt(n) yields root a0 and remainder rem = n - a0^2
// (add/sub/shift/compare only). If rem==0, n = a0^2 (a0 is a factor). Else a = a0+1 and r0 = 2*a0 + 1 - rem.
module square_fermat_core #(parameter int W=32) (
    input  logic          clk, rst, go,
    input  logic [W-1:0]  n,
    output logic [W-1:0]  f1, f2,     // factors (f1<=f2) when done & !fail
    output logic          done, fail,
    output logic [31:0]   muls, divs  // hot-path multiply/divide audit (must stay 0)
);
    typedef enum logic [2:0] {S_IDLE, S_SQRT, S_SETUP, S_SDET, S_ASTEP, S_DONE, S_FAIL} st_t;
    st_t st;

    // --- non-restoring isqrt working regs (of n) ---
    logic [W-1:0] op;          // running remainder
    logic [W-1:0] res;         // running root
    logic [W-1:0] one;         // 1 << (2k)

    // --- Fermat working regs ---
    logic [W-1:0] a, r, s, s2;
    logic [W:0]   budget;      // step bound

    wire [W-1:0] two_a1 = (a<<1) + {{(W-1){1'b0}},1'b1};   // 2a+1   (shift+add)
    wire [W-1:0] two_s1 = (s<<1) + {{(W-1){1'b0}},1'b1};   // 2s+1   (shift+add)

    always_ff @(posedge clk) begin
        if (rst) begin
            st<=S_IDLE; done<=0; fail<=0; f1<=0; f2<=0; muls<=0; divs<=0;
        end else case (st)
        S_IDLE: if (go) begin
            done<=0; fail<=0; muls<=0; divs<=0;
            op<=n; res<=0; one<=(W'(1) << (W-2));            // isqrt init (W even)
            budget<=0; st<=S_SQRT;
        end
        // ---- bit-serial non-restoring isqrt(n): res=floor(sqrt n), op=remainder ----
        S_SQRT: begin
            if (one == 0) begin
                st<=S_SETUP;
            end else if (one > op) begin
                one <= (one >> 2);                            // align / skip (shift only)
            end else begin
                if (op >= (res + one)) begin
                    op  <= op - (res + one);                  // sub
                    res <= (res >> 1) + one;                  // shift + add
                end else begin
                    res <= (res >> 1);                        // shift
                end
                one <= (one >> 2);
            end
        end
        // ---- setup: a = ceil(sqrt n), r0 = a^2 - n  (no multiply) ----
        S_SETUP: begin
            if (op == 0) begin                                // n == res^2 : perfect square, res is a factor
                f1 <= res; f2 <= res; done<=1; st<=S_DONE;
            end else begin
                a  <= res + 1;                                // ceil
                r  <= (res<<1) + {{(W-1){1'b0}},1'b1} - op;   // 2*res + 1 - rem
                s  <= 0; s2 <= 0;
                st <= S_SDET;
            end
        end
        // ---- square-detector: advance s until s^2 >= r, then test ----
        S_SDET: begin
            if ((s2 + two_s1) <= r) begin
                s2 <= s2 + two_s1; s <= s + 1;                // add + <<1
            end else if (s2 == r) begin                       // r is a perfect square b^2
                f1 <= a - s; f2 <= a + s; done<=1; st<=S_DONE;
            end else begin
                st <= S_ASTEP;                                // not square: advance a
            end
        end
        // ---- a-step: r += 2a+1 ; a++ ; bound ----
        S_ASTEP: begin
            r <= r + two_a1; a <= a + 1; budget <= budget + 1;
            if (a >= (n >> 1)) begin fail<=1; st<=S_FAIL; end // a past n/2 : give up (prime or hard)
            else st <= S_SDET;
        end
        S_DONE, S_FAIL: if (go) begin              // accept a new candidate
            done<=0; fail<=0; muls<=0; divs<=0;
            op<=n; res<=0; one<=(W'(1) << (W-2));
            budget<=0; st<=S_SQRT;
        end
        default: st<=S_IDLE;
        endcase
    end
endmodule
