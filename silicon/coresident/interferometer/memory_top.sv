`timescale 1ns/1ps
// Integrated programmable geometric memory. The DATA lives on the carrier: a word-store circulated by
// the tick C (persistent, C^30=I). select_cpu-style addressing (bank,cel)->node; INJECT writes; the tick
// circulates (STEP); READ samples; magnitude_cpu self-certifies the geometry (overlap in the golden
// alphabet). Write -> circulate 30 -> recall == written. Data lives in the geometry, not a flat latch.
module memory_top #(parameter int DW=8) (
    input  logic clk, rst,
    input  logic [1:0] mode,                 // 0 IDLE, 1 WRITE, 2 RUN(circulate), 3 READ
    input  logic we,
    input  logic [1:0] a_bank, input logic [4:0] a_cel,   // address (select_cpu spatial address)
    input  logic [DW-1:0] wdata,
    output logic [DW-1:0] rdata,
    output logic [6:0] node,
    output logic in_alph                      // magnitude self-cert (geometry intact)
);
    localparam int IDLE=0, WRITE=1, RUN=2, READ=3;
    logic [6:0] Ctick [0:119], Cinv [0:119], node_of [0:119];
    initial begin
        $readmemh("rom_tick.hex", Ctick);
        $readmemh("select_node.hex", node_of);
    end
    // build inverse of the tick once
    integer ii; logic invdone;
    initial begin invdone=0; for (ii=0; ii<120; ii=ii+1) Cinv[Ctick[ii]] = ii[6:0]; invdone=1; end

    wire [6:0] idx = a_bank*7'd30 + {2'b0,a_cel};
    assign node = node_of[idx];

    logic [DW-1:0] word [0:119];             // the carrier data store (circulates by C)
    genvar g;
    generate for (g=0; g<120; g=g+1) begin : store
        always_ff @(posedge clk) begin
            if (rst)                       word[g] <= '0;
            else if (mode==WRITE) begin
                if (we && node==g[6:0])    word[g] <= wdata;    // INJECT (delta-perm) at addressed node
            end
            else if (mode==RUN)       word[g] <= word[Cinv[g]];  // STEP: value at C^-1[g] moves to g
            // IDLE / READ: hold
        end
    end endgenerate
    assign rdata = word[node];

    // self-cert: the geometry the store rides on -- overlap <node, C(node)> stays in the golden alphabet
    magnitude_cpu #(.W(32)) u_mag (.ni(node), .nj(Ctick[node]), .dot_a(), .dot_b(), .mag(), .in_alph(in_alph));
endmodule
