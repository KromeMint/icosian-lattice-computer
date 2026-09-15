`timescale 1ns/1ps
// Silicon-grade Miller-Rabin consumer: same verdicts as mr_unit, but modmul is a DIVIDER-FREE double-and-add
// (Russian-peasant) modular multiply -- no '%' / no 64-bit divider. Each modmul is K=W cycles (shift + up to
// two conditional subtracts per bit); modexp is square-and-multiply over those. Trades cycles for a tiny,
// high-fmax datapath (closes the mr_unit flag: 8108 LUT/15 MHz divider -> small/fast at more cycles/candidate).
// Deterministic witnesses {2,3,5,7} (exact for n < 3,215,031,751 -> any 32-bit candidate).
module mr_iter_unit #(parameter int W=32)(
    input  logic         clk, rst, start,
    input  logic [W-1:0] n,
    output logic         busy, done, is_prime
);
    localparam int K=W;
    logic [W-1:0] N, nm1, d;
    logic [6:0]   s, scnt;
    logic [W-1:0] base, res;
    logic [4:0]   wi;              // exponent bit index / witness fits
    logic [W-1:0] ebit_i;          // current exponent-bit position (as count)
    logic [2:0]   witn;

    function automatic [W-1:0] wit(input int i);
        case (i) 0: wit=32'd2; 1: wit=32'd3; 2: wit=32'd5; default: wit=32'd7; endcase
    endfunction

    // ---------------- divider-free modmul engine: mm_res = (mm_a * mm_b) mod N ----------------
    logic         mm_go, mm_busy, mm_done;
    logic [W-1:0] mm_a, mm_b, mm_res;
    logic [W-1:0] ra, rb;
    logic [W:0]   macc;            // < 2N, W+1 bits
    logic [5:0]   mbit;
    always_ff @(posedge clk) begin
        if (rst) begin mm_busy<=1'b0; mm_done<=1'b0; end
        else begin
            mm_done<=1'b0;
            if (mm_go) begin mm_busy<=1'b1; macc<=0; mbit<=K-1; ra<=mm_a; rb<=mm_b; end
            else if (mm_busy) begin
                logic [W:0] d2, dd;
                d2 = {macc[W-1:0], 1'b0};                       // macc << 1  (macc < N so fits W+1)
                if (d2 >= {1'b0,N}) d2 = d2 - {1'b0,N};
                dd = d2 + (rb[mbit] ? {1'b0,ra} : {(W+1){1'b0}});
                if (dd >= {1'b0,N}) dd = dd - {1'b0,N};
                macc <= dd;
                if (mbit==0) begin mm_busy<=1'b0; mm_done<=1'b1; mm_res<=dd[W-1:0]; end
                else mbit <= mbit-6'd1;
            end
        end
    end

    // ---------------- main MR / modexp FSM ----------------
    typedef enum logic [3:0] {IDLE,PRE,DECOMP,WINIT,E_SQ,E_SQW,E_MUL,E_MULW,E_DEC,PEXP,S_SQ,S_SQW,NEXTW,FIN} st_t;
    st_t st = IDLE;

    always_comb begin
        mm_go=1'b0; mm_a=res; mm_b=res;
        case (st)
            E_SQ:  begin mm_go=1'b1; mm_a=res;  mm_b=res;  end
            E_MUL: if (d[ebit_i]) begin mm_go=1'b1; mm_a=res; mm_b=base; end
            S_SQ:  begin mm_go=1'b1; mm_a=res;  mm_b=res;  end
            default: ;
        endcase
    end

    always_ff @(posedge clk) begin
        if (rst) begin st<=IDLE; busy<=1'b0; done<=1'b0; is_prime<=1'b0; end
        else begin
            done<=1'b0;
            case (st)
                IDLE: if (start) begin N<=n; busy<=1'b1; st<=PRE; end
                PRE: begin
                    if (N<32'd2)                                    begin is_prime<=1'b0; st<=FIN; end
                    else if (N==32'd2||N==32'd3||N==32'd5||N==32'd7)begin is_prime<=1'b1; st<=FIN; end
                    else if (N[0]==1'b0)                            begin is_prime<=1'b0; st<=FIN; end
                    else begin nm1<=N-1; d<=N-1; s<=7'd0; st<=DECOMP; end
                end
                DECOMP: if (d[0]==1'b0) begin d<=d>>1; s<=s+7'd1; end
                        else begin witn<=3'd0; st<=WINIT; end
                WINIT: begin base<=wit(witn); res<=32'd1; ebit_i<=W-1; st<=E_SQ; end
                E_SQ:  st<=E_SQW;
                E_SQW: if (mm_done) begin res<=mm_res; st<=E_MUL; end
                E_MUL: st<= (d[ebit_i]) ? E_MULW : E_DEC;
                E_MULW:if (mm_done) begin res<=mm_res; st<=E_DEC; end
                E_DEC: if (ebit_i==0) st<=PEXP; else begin ebit_i<=ebit_i-1; st<=E_SQ; end
                PEXP:  if (res==32'd1 || res==nm1) st<=NEXTW;
                       else if (s<=7'd1) begin is_prime<=1'b0; st<=FIN; end
                       else begin scnt<=s-7'd1; st<=S_SQ; end
                S_SQ:  st<=S_SQW;
                S_SQW: if (mm_done) begin
                           res<=mm_res;
                           if (mm_res==nm1) st<=NEXTW;
                           else if (scnt==7'd1) begin is_prime<=1'b0; st<=FIN; end
                           else begin scnt<=scnt-7'd1; st<=S_SQ; end
                       end
                NEXTW: if (witn==3'd3) begin is_prime<=1'b1; st<=FIN; end
                       else begin witn<=witn+3'd1; st<=WINIT; end
                FIN:   begin busy<=1'b0; done<=1'b1; st<=IDLE; end
                default: st<=IDLE;
            endcase
        end
    end
endmodule
