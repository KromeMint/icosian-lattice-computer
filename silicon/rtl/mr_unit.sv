`timescale 1ns/1ps
// On-chip Miller-Rabin primality consumer for the sieve finder. Deterministic witnesses {2,3,5,7}
// (exact for n < 3,215,031,751 -> covers any 32-bit candidate we sieve). Multi-cycle: decompose n-1=d*2^s,
// then per witness a: modexp(a,d,n) by square-and-multiply, then up to s-1 squarings checking for n-1.
// modmul here is a 1-cycle 64-bit (a*b)%n -- functionally exact; SILICON refinement = Montgomery/iterative
// (the '%' is a divider). This module validates the FINDER logic (sieve->enum->MR->confirmed prime).
module mr_unit #(parameter int W=32)(
    input  logic         clk, rst,
    input  logic         start,
    input  logic [W-1:0] n,
    output logic         busy,
    output logic         done,
    output logic         is_prime
);
    function automatic [W-1:0] wit(input int i);
        case (i) 0: wit=32'd2; 1: wit=32'd3; 2: wit=32'd5; default: wit=32'd7; endcase
    endfunction
    function automatic [W-1:0] mm(input [W-1:0] a, input [W-1:0] b, input [W-1:0] m);
        logic [2*W-1:0] p; p = a * b; mm = p % m;
    endfunction

    typedef enum logic [3:0] {IDLE,PRE,DECOMP,WINIT,EXP,PEXP,SQ,NEXTW,FIN} st_t;
    st_t st = IDLE;
    logic [W-1:0] N, nm1, d, base, res, x_sq;
    logic [6:0]  s, scnt;
    logic [W-1:0] e;
    logic [2:0]  wi;

    always_ff @(posedge clk) begin
        if (rst) begin st<=IDLE; busy<=1'b0; done<=1'b0; is_prime<=1'b0; end
        else begin
            done <= 1'b0;
            case (st)
                IDLE: if (start) begin N<=n; busy<=1'b1; st<=PRE; end
                PRE: begin
                    if (N < 32'd2)                          begin is_prime<=1'b0; st<=FIN; end
                    else if (N==32'd2||N==32'd3||N==32'd5||N==32'd7) begin is_prime<=1'b1; st<=FIN; end
                    else if (N[0]==1'b0 || (N%32'd3==0) || (N%32'd5==0) || (N%32'd7==0))
                                                            begin is_prime<=1'b0; st<=FIN; end
                    else begin nm1<=N-1; d<=N-1; s<=7'd0; st<=DECOMP; end
                end
                DECOMP: if (d[0]==1'b0) begin d<=d>>1; s<=s+7'd1; end
                        else begin wi<=3'd0; st<=WINIT; end
                WINIT: begin res<=32'd1; base<=(wit(wi)%N); e<=d; st<=EXP; end
                EXP: if (e==0) st<=PEXP;
                     else begin
                        if (e[0]) res<=mm(res,base,N);
                        base<=mm(base,base,N);
                        e<=e>>1;
                     end
                PEXP: if (res==32'd1 || res==nm1) st<=NEXTW;    // witness passes
                      else if (s<=7'd1) begin is_prime<=1'b0; st<=FIN; end  // no more squarings -> composite
                      else begin scnt<=s-7'd1; st<=SQ; end
                SQ: begin
                    x_sq = mm(res,res,N); res<=x_sq;
                    if (x_sq==nm1) st<=NEXTW;                  // witness passes
                    else if (scnt==7'd1) begin is_prime<=1'b0; st<=FIN; end  // exhausted -> composite
                    else scnt<=scnt-7'd1;
                end
                NEXTW: if (wi==3'd3) begin is_prime<=1'b1; st<=FIN; end
                       else begin wi<=wi+3'd1; st<=WINIT; end
                FIN: begin busy<=1'b0; done<=1'b1; st<=IDLE; end
                default: st<=IDLE;
            endcase
        end
    end
endmodule
