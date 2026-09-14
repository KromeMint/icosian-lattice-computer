`timescale 1ns/1ps
// select_cpu -- addressable tunable-constant mesh (the manipulation memory), framework-native.
//   ADDRESS (angular): bank[1:0] (tick-loop, from magnitude+lag) x cel[4:0] (0..29, the perm/position)
//                      -> node via select_node.hex  (bijective over all 120).
//   RADIAL:  s[2:0]  -- the dyadic scale bit(s) q/2^s (the framework's radial dof), stored per cel.
//   PER-NODE CONSTANT: konst[node] -- a tunable constant written/adjusted by delta_perm (write=we).
//   MAGNITUDE readout: |<U_node, U_{C^lag(node)}>|^2 via magnitude_cpu, tuned by lag[3:0] (the C^k knob).
//   SELF-CERT: in_alph (overlap in the golden alphabet). Exact + deterministic => sim == silicon.
module select_cpu #(parameter int W=8, parameter int RB=3) (
    input  logic clk,
    input  logic we,                          // delta_perm: adjust the per-node constant this cycle
    input  logic [1:0] bank,                  // tick-loop (magnitude+lag selects this)
    input  logic [4:0] cel,                  // position in the loop (perm)
    input  logic [RB-1:0] s_in,               // radial scale bits (dyadic)
    input  logic [3:0] lag,                   // C^k magnitude tuning
    input  logic [W-1:0] delta_perm,          // the constant to write/adjust
    output logic [6:0] node,                  // resolved angular address
    output logic [W-1:0] konst_out,           // the per-node adjustable constant at this address
    output logic [RB-1:0] s_out,              // stored radial scale
    output logic [2:0] mag,                   // angular Born magnitude at (node, lag)
    output logic       in_alph                // self-cert
);
    logic [6:0] node_of [0:119];              // (bank*30+cel) -> node
    logic [6:0] tick    [0:119];              // C : tick[m] = C(m)
    initial begin $readmemh("select_node.hex", node_of); $readmemh("rom_tick.hex", tick); end

    // tunable-constant memory indexed by (node, radial page s): capacity = 120 * 2^RB locations
    localparam int NS = (1<<RB);
    logic [W-1:0] konst [0:120*NS-1];

    wire [6:0]  idx  = bank*7'd30 + {2'b0,cel};
    assign node = node_of[idx];
    wire [$clog2(120*NS)-1:0] caddr = node*NS + s_in;   // angular node x radial page -> location

    // lagged partner node = C^lag(node)  (chained tick lookups, combinational)
    function automatic logic [6:0] apply_lag(input logic [6:0] n0, input logic [3:0] k);
        logic [6:0] x; x = n0;
        for (int i=0;i<15;i++) if (i < k) x = tick[x];
        return x;
    endfunction
    wire [6:0] partner = apply_lag(node, lag);

    magnitude_cpu #(.W(32)) u_mag (.ni(node), .nj(partner), .dot_a(), .dot_b(), .mag(mag), .in_alph(in_alph));

    always_ff @(posedge clk) if (we) konst[caddr] <= delta_perm;   // delta-perm write at (node, page)
    assign konst_out = konst[caddr];
    assign s_out     = s_in;                                        // radial page echoed
endmodule
