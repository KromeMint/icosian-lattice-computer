// N parallel arithmetic ticks. Default 4 for a SIMD wiring check.
// N=120 is the architecture; unmapped 32-bit array muls make that
// netlist a yosys bomb, not a measurement. Sim the unification
// sequentially in where_what_tb. This module proves generate wiring.
module golden_tick_plate #(
    parameter int W = 32,
    parameter int N = 4
) (
    input  logic signed [N*8*W-1:0] q_in,
    input  logic signed [N*W-1:0]   s_in,
    output logic signed [N*8*W-1:0] q_out,
    output logic signed [N*W-1:0]   s_out,
    output logic                    ovf
);
    logic [N-1:0] novf;
    genvar n;
    generate
        for (n = 0; n < N; n = n + 1) begin : nd
            golden_tick #(.W(W)) u (
                .q_in  (q_in [n*8*W +: 8*W]),
                .s_in  (s_in [n*W   +: W]),
                .q_out (q_out[n*8*W +: 8*W]),
                .s_out (s_out[n*W   +: W]),
                .ovf   (novf[n])
            );
        end
    endgenerate
    assign ovf = |novf;
endmodule
