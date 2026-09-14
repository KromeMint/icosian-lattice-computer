`timescale 1ns/1ps
// 72-plate wheel-30 sieve on silicon (lean native cell). N = 8640 = 72 plates x 120 candidates.
// Each cell SELF-SEEDS from its own ROM slot (no 8640:1 seed mux), computes the native wheel-30 strike
// (divisible by 2,3,5, with the prime itself exempted), and marks on the SIEVE pulse. The result is a
// hardware POPCOUNT of survivors + an XOR checksum of survivor indices (no 8640:1 read mux) -> ILA.
// Native wheel-30 only (2,3,5) -- the framework-native residues that ride the tick phase; the engineered
// carried primes {7,11,13} are omitted so 72 plates fit the xck26. PS supplies pl_clk0; JTAG bring-up.
module sieve72_top;
    localparam int N = 8640;

    wire clk, resetn;
    bd_wrapper u_ps (.pl_clk0(clk), .pl_resetn0(resetn));
    wire rst = ~resetn;

    logic [7:0] seedrom [0:N-1];
    initial $readmemh("sieve72_seed.hex", seedrom);

    logic [4:0] phi  [0:N-1];
    logic [2:0] ex   [0:N-1];        // exempt bits for {2,3,5} (set only for the cells holding n=2,3,5)
    logic       mark [0:N-1];

    typedef enum logic [1:0] {S_WAIT, S_SIEVE, S_COUNT, S_DONE} st_t;
    st_t st; logic [7:0] wct;
    wire sieve = (st==S_SIEVE);

    genvar g;
    generate for (g=0; g<N; g=g+1) begin : cel
        wire [7:0] rw = seedrom[g];
        wire strike = ((phi[g]%5'd2==0) & ~ex[g][0])
                    | ((phi[g]%5'd3==0) & ~ex[g][1])
                    | ((phi[g]%5'd5==0) & ~ex[g][2]);
        always_ff @(posedge clk) begin
            if (rst)        begin phi[g] <= rw[4:0]; ex[g] <= rw[7:5]; mark[g] <= 1'b0; end
            else if (sieve) mark[g] <= mark[g] | strike;
        end
    end endgenerate

    // hardware reduction: survivor count + XOR-of-index checksum (combinational tree, registered at COUNT)
    logic [13:0] cnt_c; logic [15:0] chk_c;
    integer i;
    always_comb begin
        cnt_c = '0; chk_c = '0;
        for (i=0; i<N; i=i+1) if (!mark[i]) begin cnt_c = cnt_c + 14'd1; chk_c = chk_c ^ i[15:0]; end
    end

    logic [13:0] count; logic [15:0] chk; logic done;
    always_ff @(posedge clk) begin
        if (rst) begin st<=S_WAIT; wct<=0; count<=0; chk<=0; done<=0; end
        else case (st)
            S_WAIT:  begin wct<=wct+8'd1; if (wct==8'd20) st<=S_SIEVE; end
            S_SIEVE: st<=S_COUNT;                                  // sieve pulse this cycle; marks latch
            S_COUNT: begin count<=cnt_c; chk<=chk_c; st<=S_DONE; done<=1'b1; end
            S_DONE:  done<=1'b1;
            default: st<=S_WAIT;
        endcase
    end

    wire [31:0] probe0 = {1'b0, done, chk, count};   // {pad,done,chk[15:0],count[13:0]}
    ila_0 u_ila (.clk(clk), .probe0(probe0));
endmodule
