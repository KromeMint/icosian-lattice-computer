`timescale 1ns/1ps
// Benchmark #1 integrity via the PERM-PERTURBATION comparator (from the SHA finding): the on-chip self-cert
// compares each cell's carrier node to its antipodal mirror by the RELATIVE GROUP ELEMENT g = node^-1 . mir
// (Cayley/inverse), which for a correct mirror is the constant -1 element for EVERY cell. Key property: g is
// invariant under a global left-multiplication, so a drifted READOUT FRAME (frame_en, left-mult by generator
// `frame`) leaves the relative check clean while breaking a raw absolute-equality check. A single-cell fault
// (fault_en @ fault_addr, nudges one mirror by one tick) sets the sticky latch and its address, even under drift.
module sieve_fold_top #(parameter int NCAND=120) (
    input  logic clk, rst,
    input  logic seed_en, input logic [$clog2(NCAND)-1:0] seed_addr, input logic [4:0] seed_phi,
    input  logic frame_en, input logic [6:0] frame,               // readout-frame drift = left-mult by gen `frame`
    input  logic fault_en, input logic [$clog2(NCAND)-1:0] fault_addr,
    output logic sticky_rel,                                       // relative-element integrity latch
    output logic [$clog2(NCAND)-1:0] rel_err_addr,
    output logic [12:0] raw_falsealarm                             // # cells failing a RAW absolute check
);
    logic [6:0] cay [0:120*120-1];
    logic [6:0] inv [0:119];
    logic [6:0] neg [0:119];
    logic [6:0] tk  [0:119];
    logic [6:0] p2n [0:29];
    initial begin
        $readmemh("cayley.hex", cay); $readmemh("rom_inv.hex", inv);
        $readmemh("rom_neg.hex", neg); $readmemh("rom_tick.hex", tk); $readmemh("phi2node.hex", p2n);
    end
    localparam logic [6:0] IDENT = 7'd119;
    wire [6:0] NEG1 = neg[IDENT];                                  // the -1 element (expected relative constant)

    logic [4:0] phi [0:NCAND-1];
    genvar g;
    generate for (g=0; g<NCAND; g=g+1) begin : cel
        always_ff @(posedge clk) begin
            if (rst) phi[g] <= 5'd0;
            else if (seed_en && seed_addr==g[$clog2(NCAND)-1:0]) phi[g] <= seed_phi;
        end
    end endgenerate

    logic [6:0] node   [0:NCAND-1];
    logic [6:0] mir    [0:NCAND-1];
    logic [6:0] node_e [0:NCAND-1];
    logic [6:0] mir_e  [0:NCAND-1];
    logic [6:0] grel   [0:NCAND-1];
    logic       cell_bad[0:NCAND-1];
    logic       raw_bad [0:NCAND-1];
    generate for (g=0; g<NCAND; g=g+1) begin : cmp
        assign node[g] = p2n[phi[g]];                                                  // phase -> carrier node C^phi
        assign mir[g]  = (fault_en && fault_addr==g[$clog2(NCAND)-1:0]) ? tk[neg[node[g]]]   // faulted: nudge +1 tick
                                                                        : neg[node[g]];      // correct antipodal mirror
        assign node_e[g] = frame_en ? cay[frame*7'd120 + node[g]] : node[g];           // apply readout-frame drift
        assign mir_e[g]  = frame_en ? cay[frame*7'd120 + mir[g]]  : mir[g];
        assign grel[g]   = cay[inv[node_e[g]]*7'd120 + mir_e[g]];                       // relative element g = o^-1.m
        assign cell_bad[g] = (grel[g] != NEG1);                                        // relative integrity
        assign raw_bad[g]  = (node_e[g] != node[g]);                                   // raw absolute check vs pristine
    end endgenerate

    always_comb begin
        sticky_rel = 1'b0; rel_err_addr = '0; raw_falsealarm = 13'd0;
        for (int i=0; i<NCAND; i++) begin
            if (cell_bad[i]) begin
                if (!sticky_rel) rel_err_addr = i[$clog2(NCAND)-1:0];
                sticky_rel = 1'b1;
            end
            if (raw_bad[i]) raw_falsealarm = raw_falsealarm + 13'd1;
        end
    end
endmodule
