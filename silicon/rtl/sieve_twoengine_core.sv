`timescale 1ns/1ps
// TWO-ENGINE (left + chiral-right) concurrent sieve core. The carrier is SU(2)_L x SU(2)_R (independent,
// commuting), so two engines run with zero contention. Realized here by splitting the window's TICK range at
// K=NTICKS_HALF: ENGINE 0 (left) runs ticks [0,K) from base seeds; ENGINE 1 (right) runs ticks [K,2K) from
// seeds PRE-ADVANCED by K ticks (baked constants -> no runtime modulo). Both run K ticks CONCURRENTLY, so a
// window that took 2K ticks single-engine finishes in K -> 2x throughput. Combined count/chk == single-engine.
module sieve_twoengine_core #(
    parameter int ENGINE=0, parameter int NMAX=8642, parameter int NTICKS_HALF=144
)(
    input  logic clk, rst, go,
    output logic [13:0] count, output logic [15:0] chk, output logic done
);
    localparam int NSP=8;
    // LEFT seeds (base-2 window)                          RIGHT seeds (advanced K=144 ticks)
    localparam logic [13:0] NL [0:NSP-1] = '{14'd31,14'd7,14'd11,14'd13,14'd17,14'd19,14'd23,14'd29};
    localparam logic [13:0] NR [0:NSP-1] = '{14'd4351,14'd4327,14'd4331,14'd4333,14'd4337,14'd4339,14'd4343,14'd4349};
    localparam logic [2:0]  C7L [0:NSP-1] = '{3'd3,3'd0,3'd4,3'd6,3'd3,3'd5,3'd2,3'd1};
    localparam logic [2:0]  C7R [0:NSP-1] = '{3'd4,3'd1,3'd5,3'd0,3'd4,3'd6,3'd3,3'd2};
    localparam logic [3:0]  C11L[0:NSP-1] = '{4'd9,4'd7,4'd0,4'd2,4'd6,4'd8,4'd1,4'd7};
    localparam logic [3:0]  C11R[0:NSP-1] = '{4'd6,4'd4,4'd8,4'd10,4'd3,4'd5,4'd9,4'd4};
    localparam logic [3:0]  C13L[0:NSP-1] = '{4'd5,4'd7,4'd11,4'd0,4'd4,4'd6,4'd10,4'd3};
    localparam logic [3:0]  C13R[0:NSP-1] = '{4'd9,4'd11,4'd2,4'd4,4'd8,4'd10,4'd1,4'd7};
    // left seeds 2,3,5 into the accumulators; right is a continuation (no re-seed)
    localparam logic [13:0] CNT0 = (ENGINE==0) ? 14'd3 : 14'd0;
    localparam logic [15:0] CHK0 = (ENGINE==0) ? 16'd2 : 16'd0;

    logic [13:0] n [0:NSP-1]; logic [2:0] c7 [0:NSP-1]; logic [3:0] c11 [0:NSP-1]; logic [3:0] c13 [0:NSP-1];
    typedef enum logic [1:0] {S_WAIT,S_RUN,S_DONE} st_t; st_t st=S_WAIT;
    logic [15:0] tk;

    logic surv [0:NSP-1]; logic [13:0] idx [0:NSP-1];
    genvar g;
    generate for (g=0; g<NSP; g=g+1) begin : sp
        wire strike = (c7[g]==3'd0 && n[g]!=14'd7)|(c11[g]==4'd0 && n[g]!=14'd11)|(c13[g]==4'd0 && n[g]!=14'd13);
        wire alive  = (n[g] < NMAX[13:0]);
        assign surv[g] = (st==S_RUN) & alive & ~strike;
        assign idx[g]  = n[g] - 14'd2;
    end endgenerate
    logic [3:0] pc; logic [15:0] xr;
    always_comb begin
        pc=4'd0; xr=16'd0;
        for (int i=0;i<NSP;i++) if (surv[i]) begin pc=pc+4'd1; xr=xr^{2'b0,idx[i]}; end
    end
    integer j;
    always_ff @(posedge clk) begin
        if (rst) begin st<=S_WAIT; tk<=16'd0; done<=1'b0; count<=CNT0; chk<=CHK0; end
        else case (st)
            S_WAIT: if (go) begin
                st<=S_RUN; tk<=16'd0; count<=CNT0; chk<=CHK0; done<=1'b0;
                for (j=0;j<NSP;j++) begin
                    n[j]  <= (ENGINE==0)?NL[j]  :NR[j];
                    c7[j] <= (ENGINE==0)?C7L[j] :C7R[j];
                    c11[j]<= (ENGINE==0)?C11L[j]:C11R[j];
                    c13[j]<= (ENGINE==0)?C13L[j]:C13R[j];
                end
            end
            S_RUN: begin
                count <= count + {10'd0,pc};
                chk   <= chk ^ xr;
                for (j=0;j<NSP;j++) if (n[j] < NMAX[13:0]) begin
                    n[j]   <= n[j] + 14'd30;
                    c7[j]  <= (c7[j] >=3'd5)?(c7[j] -3'd5):(c7[j] +3'd2);
                    c11[j] <= (c11[j]>=4'd3)?(c11[j]-4'd3):(c11[j]+4'd8);
                    c13[j] <= (c13[j]>=4'd9)?(c13[j]-4'd9):(c13[j]+4'd4);
                end
                if (tk == NTICKS_HALF-1) begin st<=S_DONE; done<=1'b1; end else tk<=tk+16'd1;
            end
            S_DONE: done<=1'b1;
            default: st<=S_WAIT;
        endcase
    end
endmodule
