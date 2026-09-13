// Parameterized N-plate permutation stack for resource measurement.
// Each plate gets a DISTINCT seed (seed ^ plate-id per node) so plates don't collapse, ticks
// independently, and its FULL state is folded into the probe so nothing is trimmed. This measures
// the honest per-plate LUT/FF (coupling is routing, ~0 LUT, measured separately at place+route).
module scaled_perm #(parameter int NP = 6, parameter int NB = 7) (
    input  logic                clk,
    input  logic                rst,
    input  logic                load,
    input  logic                enable,
    input  logic [120*NB-1:0]   seed,
    output logic [NB-1:0]       probe
);
    localparam int W = 120*NB;
    logic [W-1:0] sout [0:NP-1];
    logic [W-1:0] sin  [0:NP-1];

    genvar p, n;
    generate
        for (p = 0; p < NP; p = p + 1) begin : plates
            // distinct per-plate seed: XOR each node's field with (plate id + node index)
            for (n = 0; n < 120; n = n + 1) begin : mix
                assign sin[p][n*NB +: NB] = seed[n*NB +: NB] ^ (p[NB-1:0] + n[NB-1:0]);
            end
            prime_group_tick #(.NODE_BITS(NB)) u (
                .clk(clk), .rst(rst), .load(load), .enable(enable),
                .state_in(sin[p]), .state_out(sout[p]));
        end
    endgenerate

    // realistic STAGED readout: each plate reduces its own state to a LOCAL registered status
    // (keeps every FF observed, but the reduction is plate-local), then combine the NP statuses.
    logic [NB-1:0] pstat [0:NP-1];
    generate
        for (p = 0; p < NP; p = p + 1) begin : rd
            logic [NB-1:0] pacc;
            integer ni;
            always_comb begin
                pacc = '0;
                for (ni = 0; ni < 120; ni = ni + 1) pacc = pacc ^ sout[p][ni*NB +: NB];
            end
            always_ff @(posedge clk) pstat[p] <= pacc;   // per-plate local registered status
        end
    endgenerate
    integer pj;
    logic [NB-1:0] acc;
    always_comb begin
        acc = '0;
        for (pj = 0; pj < NP; pj = pj + 1) acc = acc ^ pstat[pj];   // small NP-way combine
    end
    logic [NB-1:0] probe_q;
    always_ff @(posedge clk) probe_q <= acc;
    assign probe = probe_q;
endmodule
