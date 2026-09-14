`timescale 1ns/1ps
// select_cpu -- addressable tunable-constant mesh (the manipulation memory), framework-native.
//   ADDRESS (angular): bank[1:0] (tick-loop, from magnitude+lag) x cel[4:0] (0..29, the perm/position)
//                      -> node via select_node.hex  (bijective over all 120).
//   RADIAL (page): s indexes a golden dilation shell (norm ~ phi^{2s}); each shell is exact in Z[phi]
//                  and norm-distinguishable. The int64 ladder holds NS=93 stably-distinguishable shells
//                  (~1.39 bits/shell). So a location is (node, s) -> capacity 120 * NS.
//   PER-NODE CONSTANT: konst[node,s] -- tunable constant written/adjusted by delta_perm (write=we).
//   MAGNITUDE readout: |<U_node, U_{C^lag(node)}>|^2 via magnitude_cpu, tuned by lag[3:0] (the C^k knob).
//   SELF-CERT: in_alph (overlap in golden alphabet) + addr_valid (radial page in range).
module select_cpu #(parameter int W=16, parameter int NS=93) (   // NS = radial pages (int64 ladder depth)
    input  logic clk,
    input  logic we,
    input  logic [1:0] bank,
    input  logic [4:0] cel,
    input  logic [$clog2(NS)-1:0] s_in,       // radial page (golden shell index 0..NS-1)
    input  logic [3:0] lag,
    input  logic [W-1:0] delta_perm,
    output logic [6:0] node,
    output logic [W-1:0] konst_out,
    output logic [$clog2(NS)-1:0] s_out,
    output logic [2:0] mag,
    output logic       in_alph,
    output logic       addr_valid
);
    logic [6:0] node_of [0:119];
    logic [6:0] tick    [0:119];
    initial begin $readmemh("select_node.hex", node_of); $readmemh("rom_tick.hex", tick); end

    logic [W-1:0] konst [0:120*NS-1];         // tunable-constant memory: 120 angular x NS radial pages

    wire [6:0] idx  = bank*7'd30 + {2'b0,cel};
    assign node = node_of[idx];
    wire [$clog2(120*NS)-1:0] caddr = node*NS + s_in;
    assign addr_valid = (s_in < NS);          // radial page in range

    function automatic logic [6:0] apply_lag(input logic [6:0] n0, input logic [3:0] k);
        logic [6:0] x; x = n0;
        for (int i=0;i<15;i++) if (i < k) x = tick[x];
        return x;
    endfunction
    wire [6:0] partner = apply_lag(node, lag);
    magnitude_cpu #(.W(32)) u_mag (.ni(node), .nj(partner), .dot_a(), .dot_b(), .mag(mag), .in_alph(in_alph));

    always_ff @(posedge clk) if (we) konst[caddr] <= delta_perm;
    assign konst_out = konst[caddr];
    assign s_out     = s_in;
endmodule
