// LAG primitive: sk = C^k(s0), k selectable 0..KMAX-1. The relative group element C^k as a dialable
// knob. Built from a chain of combinational C-permutes (each is pure wiring, ~0 LUT) plus a k-select
// mux -- group-native, NOT a delay line. k=0 -> identity, k=15 -> the fold (antipode).
module lag_barrel #(parameter int NB = 7, parameter int KMAX = 16) (
    input  logic [120*NB-1:0] s0,
    input  logic [3:0]        k,
    output logic [120*NB-1:0] sk
);
    logic [120*NB-1:0] tap [0:KMAX-1];
    assign tap[0] = s0;
    genvar i;
    generate
        for (i=1; i<KMAX; i=i+1) begin : chain
            carrier_perm_comb #(.NB(NB)) u (.state_in(tap[i-1]), .nxt(tap[i]));
        end
    endgenerate
    assign sk = tap[k];
endmodule
