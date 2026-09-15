`timescale 1ns/1ps
// Native-finder compute core: F_n mod m by FAST DOUBLING (the golden phi-power recurrence, phi^2=phi+1).
// This is the heart of the Lucas/Fibonacci primality finder (one such unit per lag-store lane; the tick
// advances all lanes in parallel). Modular multiply is the divider-free double-and-add (no '%', 0 DSP).
//   fast doubling:  F_2k   = F_k*(2 F_{k+1} - F_k)     F_2k+1 = F_k^2 + F_{k+1}^2
// process bits of n MSB->LSB; (a,b)=(F_k,F_{k+1}); bit0 -> (c,d), bit1 -> (d, c+d).
module fib_doubling_core #(parameter int W=32)(
    input  logic         clk, rst, start,
    input  logic [W-1:0] n, m,
    output logic         busy, done,
    output logic [W-1:0] fn                 // F_n mod m
);
    // ---- divider-free modmul: p = (x*y) mod m, K=W cycles ----
    logic         mm_go, mm_busy, mm_done;
    logic [W-1:0] mm_x, mm_y, mm_r, rx, ry;
    logic [W:0]   acc; logic [5:0] bit_i;
    always_ff @(posedge clk) begin
        if (rst) begin mm_busy<=1'b0; mm_done<=1'b0; end
        else begin
            mm_done<=1'b0;
            if (mm_go) begin mm_busy<=1'b1; acc<=0; bit_i<=W-1; rx<=mm_x; ry<=mm_y; end
            else if (mm_busy) begin
                logic [W:0] d2, dd;
                d2 = {acc[W-1:0],1'b0}; if (d2>={1'b0,m}) d2=d2-{1'b0,m};
                dd = d2 + (ry[bit_i] ? {1'b0,rx} : {(W+1){1'b0}}); if (dd>={1'b0,m}) dd=dd-{1'b0,m};
                acc<=dd;
                if (bit_i==0) begin mm_busy<=1'b0; mm_done<=1'b1; mm_r<=dd[W-1:0]; end
                else bit_i<=bit_i-6'd1;
            end
        end
    end
    // mod add / sub helpers
    function automatic [W-1:0] madd(input [W-1:0] x,y); logic [W:0] s; s=x+y; madd=(s>={1'b0,m})?(s-{1'b0,m}):s[W-1:0]; endfunction
    function automatic [W-1:0] msub(input [W-1:0] x,y); msub=(x>=y)?(x-y):(x+m-y); endfunction

    typedef enum logic [3:0] {IDLE,INIT,B0,B0W,B1,B1W,B2,B2W,NEXT,FIN} st_t;
    st_t st=IDLE;
    logic [W-1:0] a,b,c,sa,sb;   // a=F_k, b=F_{k+1}
    logic [5:0]  bi;             // current bit index of n (MSB..0)
    logic [5:0]  top;

    always_comb begin
        mm_go=1'b0; mm_x=a; mm_y=b;
        case (st)
            B0: begin mm_go=1'b1; mm_x=a; mm_y=msub(madd(b,b),a); end   // a*(2b-a)  -> F_2k
            B1: begin mm_go=1'b1; mm_x=a; mm_y=a;            end        // a^2
            B2: begin mm_go=1'b1; mm_x=b; mm_y=b;            end        // b^2
            default: ;
        endcase
    end

    always_ff @(posedge clk) begin
        if (rst) begin st<=IDLE; busy<=1'b0; done<=1'b0; end
        else begin
            done<=1'b0;
            case (st)
                IDLE: if (start) begin
                    busy<=1'b1;
                    // top bit index of n
                    top<=0;
                    for (int k=0;k<W;k++) if (n[k]) top<=k[5:0];
                    a<=0 % m; b<=1 % m;      // F_0, F_1
                    st<=INIT;
                end
                INIT: begin bi<=top; st<=B0; end
                B0:  st<=B0W;
                B0W: if (mm_done) begin c<=mm_r; st<=B1; end
                B1:  st<=B1W;
                B1W: if (mm_done) begin sa<=mm_r; st<=B2; end
                B2:  st<=B2W;
                B2W: if (mm_done) begin
                        logic [W-1:0] d; d = madd(sa, mm_r);   // F_2k+1 = a^2 + b^2  (sa + this b^2)
                        if (n[bi]) begin a<=d; b<=madd(c,d); end
                        else       begin a<=c; b<=d;          end
                        st<=NEXT;
                     end
                NEXT: if (bi==0) begin fn<=a; done<=1'b1; busy<=1'b0; st<=IDLE; end
                      else begin bi<=bi-6'd1; st<=B0; end
                default: st<=IDLE;
            endcase
        end
    end
endmodule
