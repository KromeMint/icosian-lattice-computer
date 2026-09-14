`timescale 1ns/1ps
// PROGRAMMABLE recurrence sieve core: same FIXED 8-spoke resident set as sieve_recur_core, but the window
// end `nmax` is a RUNTIME input (from VIO) instead of a synth parameter, and the run SELF-TERMINATES when
// every spoke has ticked past nmax. So ONE bitstream sieves any window [2, nmax) -- span is a runtime knob,
// not a synthesized dimension. Seeds are compile-time constants (base-2 window positions) and are re-loaded
// on every `go`, so each run starts clean with no reset-pulse dependency. Widened to 24-bit for spans ~6M.
//
// One tick = +30 (H30 equatorial transport = "next integer"); carried residues advance by (30 mod p):
// +2 mod7, +8 mod11, +4 mod13 -- pure recurrence, never recomputed. A spoke is a survivor this tick if
// in-window and struck by none of 7/11/13 (its own prime exempt). 2,3,5 handled structurally by the wheel
// and seeded into the accumulators (count seed 3; chk seed 2 = idx(2)^idx(3)^idx(5) = 0^1^3). Requires nmax>=6.
module sieve_recur_prog_core (
    input  logic        clk, rst, go,
    input  logic [23:0] nmax,
    output logic [23:0] count,
    output logic [23:0] chk,
    output logic [23:0] ticks,
    output logic        done
);
    localparam int NSP = 8;
    localparam logic [23:0] N_SEED  [0:NSP-1] = '{24'd31,24'd7,24'd11,24'd13,24'd17,24'd19,24'd23,24'd29};
    localparam logic [2:0]  C7_SEED [0:NSP-1] = '{3'd3,3'd0,3'd4,3'd6,3'd3,3'd5,3'd2,3'd1};
    localparam logic [3:0]  C11_SEED[0:NSP-1] = '{4'd9,4'd7,4'd0,4'd2,4'd6,4'd8,4'd1,4'd7};
    localparam logic [3:0]  C13_SEED[0:NSP-1] = '{4'd5,4'd7,4'd11,4'd0,4'd4,4'd6,4'd10,4'd3};

    logic [23:0] n   [0:NSP-1];
    logic [2:0]  c7  [0:NSP-1];
    logic [3:0]  c11 [0:NSP-1];
    logic [3:0]  c13 [0:NSP-1];

    typedef enum logic [1:0] {S_WAIT,S_RUN,S_DONE} st_t;
    st_t st = S_WAIT;

    logic [NSP-1:0] alive_v;
    logic           surv [0:NSP-1];
    logic [23:0]    idx  [0:NSP-1];
    genvar g;
    generate for (g=0; g<NSP; g=g+1) begin : sp
        wire strike = (c7[g]==3'd0  && n[g]!=24'd7 )
                    | (c11[g]==4'd0 && n[g]!=24'd11)
                    | (c13[g]==4'd0 && n[g]!=24'd13);
        assign alive_v[g] = (n[g] < nmax);
        assign surv[g]    = (st==S_RUN) & alive_v[g] & ~strike;
        assign idx[g]     = n[g] - 24'd2;
    end endgenerate
    wire any_alive = |alive_v;

    logic [3:0]  pc;
    logic [23:0] xr;
    always_comb begin
        pc = 4'd0; xr = 24'd0;
        for (int i=0;i<NSP;i++) if (surv[i]) begin pc = pc + 4'd1; xr = xr ^ idx[i]; end
    end

    integer j;
    always_ff @(posedge clk) begin
        if (rst) begin st<=S_WAIT; done<=1'b0; count<=24'd3; chk<=24'd2; ticks<=24'd0; end
        else case (st)
            S_WAIT: if (go) begin
                        st<=S_RUN; done<=1'b0; count<=24'd3; chk<=24'd2; ticks<=24'd0;
                        for (j=0;j<NSP;j++) begin
                            n[j]<=N_SEED[j]; c7[j]<=C7_SEED[j]; c11[j]<=C11_SEED[j]; c13[j]<=C13_SEED[j];
                        end
                    end
            S_RUN:  if (any_alive) begin
                        count <= count + {20'd0, pc};
                        chk   <= chk ^ xr;
                        ticks <= ticks + 24'd1;
                        for (j=0;j<NSP;j++) if (n[j] < nmax) begin
                            n[j]   <= n[j] + 24'd30;
                            c7[j]  <= (c7[j]  >= 3'd5) ? (c7[j]  - 3'd5) : (c7[j]  + 3'd2);   // +30 mod 7
                            c11[j] <= (c11[j] >= 4'd3) ? (c11[j] - 4'd3) : (c11[j] + 4'd8);   // +30 mod 11
                            c13[j] <= (c13[j] >= 4'd9) ? (c13[j] - 4'd9) : (c13[j] + 4'd4);   // +30 mod 13
                        end
                    end else begin
                        st<=S_DONE; done<=1'b1;
                    end
            S_DONE: if (!go) begin st<=S_WAIT; done<=1'b0; end else done<=1'b1;
            default: st<=S_WAIT;
        endcase
    end
endmodule
