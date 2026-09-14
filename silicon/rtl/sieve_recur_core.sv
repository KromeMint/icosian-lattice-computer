`timescale 1ns/1ps
// RECURRENCE sieve core: a FIXED 8-spoke resident set ticks through the window [N0, NMAX).
// Spokes = residues coprime to 30; each carries c7,c11,c13 (mod 7,11,13). One tick advances every spoke by
// +30 (the wheel-turn = H30 equatorial transport = "next integer"), so the carried residues advance by
// (30 mod p): +2 mod7, +8 mod11, +4 mod13 -- pure recurrence, never recomputed. A spoke is a survivor this
// tick if in-window and struck by none of 7/11/13 (its own prime exempt). 2,3,5 are handled structurally by
// the wheel and seeded into the accumulators. Survivor count + XOR-of-window-index checksum accumulate over
// ticks (an 8-wide accumulate, NOT a wide combinational cone). Window = tick count. Seeds are FF-INIT
// constants (baked into config -> no reset-pulse dependency, avoids the seed-load bug).
module sieve_recur_core #(parameter int N0=2, parameter int NMAX=8642, parameter int NTICKS=289) (
    input  logic clk, rst, go,
    output logic [13:0] count, output logic [15:0] chk, output logic done
);
    localparam int NSP=8;
    logic [13:0] n   [0:NSP-1] = '{14'd31,14'd7,14'd11,14'd13,14'd17,14'd19,14'd23,14'd29};
    logic [2:0]  c7  [0:NSP-1] = '{3'd3,3'd0,3'd4,3'd6,3'd3,3'd5,3'd2,3'd1};
    logic [3:0]  c11 [0:NSP-1] = '{4'd9,4'd7,4'd0,4'd2,4'd6,4'd8,4'd1,4'd7};
    logic [3:0]  c13 [0:NSP-1] = '{4'd5,4'd7,4'd11,4'd0,4'd4,4'd6,4'd10,4'd3};

    typedef enum logic [1:0] {S_WAIT,S_RUN,S_DONE} st_t;
    st_t st = S_WAIT;
    logic [15:0] tk = 0;

    logic        surv [0:NSP-1];
    logic [13:0] idx  [0:NSP-1];
    genvar g;
    generate for (g=0; g<NSP; g=g+1) begin : sp
        wire strike = (c7[g]==3'd0  && n[g]!=14'd7 )
                    | (c11[g]==4'd0 && n[g]!=14'd11)
                    | (c13[g]==4'd0 && n[g]!=14'd13);
        wire alive  = (n[g] < NMAX[13:0]);
        assign surv[g] = (st==S_RUN) & alive & ~strike;
        assign idx[g]  = n[g] - N0[13:0];
    end endgenerate

    logic [3:0]  pc;
    logic [15:0] xr;
    always_comb begin
        pc = 4'd0; xr = 16'd0;
        for (int i=0;i<NSP;i++) if (surv[i]) begin pc = pc + 4'd1; xr = xr ^ {2'b0, idx[i]}; end
    end

    integer j;
    always_ff @(posedge clk) begin
        if (rst) begin st<=S_WAIT; tk<=16'd0; done<=1'b0; count<=14'd3; chk<=16'd2; end
        else case (st)
            S_WAIT: if (go) begin st<=S_RUN; tk<=16'd0; count<=14'd3; chk<=16'd2; done<=1'b0; end
            S_RUN:  begin
                count <= count + {10'd0, pc};
                chk   <= chk ^ xr;
                for (j=0;j<NSP;j++) if (n[j] < NMAX[13:0]) begin
                    n[j]   <= n[j] + 14'd30;
                    c7[j]  <= (c7[j]  >= 3'd5) ? (c7[j]  - 3'd5) : (c7[j]  + 3'd2);   // +30 mod 7
                    c11[j] <= (c11[j] >= 4'd3) ? (c11[j] - 4'd3) : (c11[j] + 4'd8);   // +30 mod 11
                    c13[j] <= (c13[j] >= 4'd9) ? (c13[j] - 4'd9) : (c13[j] + 4'd4);   // +30 mod 13
                end
                if (tk == NTICKS-1) begin st<=S_DONE; done<=1'b1; end else tk<=tk+16'd1;
            end
            S_DONE: done<=1'b1;
            default: st<=S_WAIT;
        endcase
    end
endmodule
