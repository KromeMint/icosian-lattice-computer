`timescale 1ns/1ps
// Carrier-native shader-cache FINGERPRINT: a streaming tick-hash. Two chiral lanes (a=left, b=right), 128-bit
// state; each input word: inject (xor), tick-rotate (by Coxeter 30 & co-primes), chiral cross-couple, and fold
// (antipode) every 15 words; then 3 finalization rounds. MULTIPLY-FREE (xor/add/rotate) -> no divider, no DSP.
// Streaming: pulse start, drive in_valid/in_word (in_last on final word), read out_hash when out_valid.
module tick_hash_core (
    input  logic        clk, rst, start,
    input  logic        in_valid, in_last,
    input  logic [63:0] in_word,
    output logic        out_valid,
    output logic [63:0] out_hash
);
    localparam logic [63:0] SEED_A = 64'h9E3779B97F4A7C15;
    localparam logic [63:0] SEED_B = 64'hFB04E8828C6A2F61;
    function automatic [63:0] rotl(input [63:0] x, input int r);
        rotl = (x << r) | (x >> (64-r));
    endfunction

    typedef enum logic [1:0] {S_IDLE,S_ABSORB,S_FIN,S_OUT} st_t;
    st_t st = S_IDLE;
    logic [63:0] a, b;
    logic [3:0]  wi;      // mod-15 word counter for the fold
    logic [1:0]  fin;

    // absorb combinational (matches the Python reference exactly)
    logic [63:0] ta1, tb1, ta2, tb2, a_nx, b_nx;
    always_comb begin
        ta1 = rotl(a ^ in_word, 11);
        tb1 = rotl(b, 30);
        ta2 = ta1 + tb1;
        tb2 = rotl(tb1 ^ ta2, 7);
        if (wi == 4'd14) begin a_nx = tb2 ^ rotl(ta2,30); b_nx = ta2 ^ rotl(tb2,15); end
        else             begin a_nx = ta2;                b_nx = tb2;                end
    end
    // finalization round combinational
    logic [63:0] fa, fb;
    always_comb begin
        fa = a + rotl(b,17);
        fb = b ^ rotl(fa,29);
    end

    always_ff @(posedge clk) begin
        if (rst) begin st<=S_IDLE; out_valid<=1'b0; end
        else begin
            out_valid<=1'b0;
            case (st)
                S_IDLE: if (start) begin a<=SEED_A; b<=SEED_B; wi<=4'd0; st<=S_ABSORB; end
                S_ABSORB: if (in_valid) begin
                    a <= a_nx; b <= b_nx;
                    wi <= (wi==4'd14) ? 4'd0 : wi+4'd1;
                    if (in_last) begin fin<=2'd0; st<=S_FIN; end
                end
                S_FIN: begin
                    a <= rotl(fa,11);
                    b <= rotl(fb,30);
                    if (fin==2'd2) st<=S_OUT; else fin<=fin+2'd1;
                end
                S_OUT: begin
                    out_hash  <= a ^ b ^ rotl(a,30) ^ rotl(b,15);
                    out_valid <= 1'b1;
                    st <= S_IDLE;
                end
                default: st<=S_IDLE;
            endcase
        end
    end
endmodule
