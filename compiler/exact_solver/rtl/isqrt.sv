`timescale 1ns/1ps
// Exact integer square root + perfect-square flag (combinational, 0 DSP, no float).
//   root = floor(sqrt(x));  perfect = (root*root == x)
// Bit-by-bit "res/bit" method: after the loop the remainder n==0 iff x is a perfect square.
module isqrt #(parameter int N = 32) (          // N even
    input  logic [N-1:0]   x,
    output logic [N/2-1:0] root,
    output logic           perfect
);
    logic [N-1:0] n, res, bit_;
    always_comb begin
        n = x; res = '0; bit_ = {2'b01, {(N-2){1'b0}}};   // 1 << (N-2)
        for (int i = 0; i < N/2; i++) begin
            if (n >= res + bit_) begin
                n   = n - (res + bit_);
                res = (res >> 1) + bit_;
            end else begin
                res = res >> 1;
            end
            bit_ = bit_ >> 2;
        end
        root    = res[N/2-1:0];
        perfect = (n == '0);
    end
endmodule
