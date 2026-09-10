// One dyadic normalize step: if all eight lanes are even and not all zero,
// arithmetic-shift each lane and decrement s. Value is unchanged.
// C^n stays in W=32; unnormalized C^30 needs 61 bits.
module golden_norm #(
    parameter int W = 32
) (
    input  logic signed [8*W-1:0] q_in,
    input  logic signed [W-1:0]   s_in,
    output logic signed [8*W-1:0] q_out,
    output logic signed [W-1:0]   s_out,
    output logic                  did
);
    wire [7:0] even;
    genvar k;
    generate
        for (k = 0; k < 8; k = k + 1) begin : ev
            assign even[k] = ~q_in[k*W];
        end
    endgenerate
    wire all_even = &even;
    wire all_zero = (q_in == '0);
    assign did = all_even & ~all_zero;

    generate
        for (k = 0; k < 8; k = k + 1) begin : sh
            wire signed [W-1:0] lane = q_in[k*W +: W];
            assign q_out[k*W +: W] = did ? (lane >>> 1) : lane;
        end
    endgenerate
    assign s_out = did ? (s_in - 1) : s_in;
endmodule
