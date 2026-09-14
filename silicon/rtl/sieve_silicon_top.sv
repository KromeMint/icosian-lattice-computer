`timescale 1ns/1ps
// Sieve silicon harness. PS (bd_wrapper) supplies clk + active-low reset. On-chip FSM seeds a fixed window
// [2,122) into sieve_top from a baked ROM, pulses the wheel-30 SIEVE, scans the mark lane into a 120-bit
// bitmap and counts survivors, then holds. The ILA captures {survivor_count, mark_bitmap} for bit-exact
// comparison against sim (30 survivors). No VIO, no PS software -- pure JTAG bring-up.
module sieve_silicon_top;
    localparam int N = 120;

    wire clk, resetn;
    bd_wrapper u_ps (.pl_clk0(clk), .pl_resetn0(resetn));
    wire rst = ~resetn;

    logic [31:0] seedrom [0:N-1];
    initial $readmemh("sieve_seed.hex", seedrom);

    typedef enum logic [2:0] {S_WAIT, S_SEED, S_SIEVE, S_SCAN, S_DONE} st_t;
    st_t st;
    logic [7:0] wct;
    logic [6:0] k, j;
    logic [119:0] bitmap;
    logic [7:0]   count;
    logic         done;

    wire [31:0] rw = seedrom[k];
    // combinational control into the sieve
    wire        seed_en = (st==S_SEED);
    wire        sieve   = (st==S_SIEVE);
    wire        tick    = 1'b0;
    wire [6:0]  seed_addr = k;
    wire [4:0]  seed_phi  = rw[4:0];
    wire [2:0]  seed_c7   = rw[7:5];
    wire [3:0]  seed_c11  = rw[11:8];
    wire [3:0]  seed_c13  = rw[15:12];
    wire [12:0] seed_n    = rw[28:16];
    wire [6:0]  raddr = j;
    wire [4:0]  phi_o; wire mark_o;

    sieve_top #(.NCAND(N)) u_s (.clk(clk), .rst(rst), .tick(tick), .sieve(sieve),
        .seed_en(seed_en), .seed_addr(seed_addr), .seed_phi(seed_phi), .seed_c7(seed_c7),
        .seed_c11(seed_c11), .seed_c13(seed_c13), .seed_n(seed_n),
        .raddr(raddr), .phi_o(phi_o), .mark_o(mark_o));

    always_ff @(posedge clk) begin
        if (rst) begin
            st<=S_WAIT; wct<=0; k<=0; j<=0; bitmap<=0; count<=0; done<=0;
        end else begin
            case (st)
                S_WAIT:  begin wct<=wct+8'd1; if (wct==8'd20) begin st<=S_SEED; k<=0; end end
                S_SEED:  begin if (k==N-1) begin st<=S_SIEVE; k<=0; end else k<=k+7'd1; end
                S_SIEVE: begin st<=S_SCAN; j<=0; end                    // sieve pulse this cycle; marks latch
                S_SCAN:  begin
                             bitmap[j] <= mark_o;                        // mark_o = mark[j] (combinational)
                             if (!mark_o) count <= count + 8'd1;
                             if (j==N-1) begin st<=S_DONE; done<=1'b1; end else j<=j+7'd1;
                         end
                S_DONE:  begin done<=1'b1; end                          // hold: bitmap+count frozen
                default: st<=S_WAIT;
            endcase
        end
    end

    // ILA: probe0 = {8'b0, 120-bit mark bitmap}; probe1 = {done, count}
    wire [127:0] probe0 = {8'b0, bitmap};
    wire [15:0]  probe1 = {7'b0, done, count};
    ila_0 u_ila (.clk(clk), .probe0(probe0), .probe1(probe1));
endmodule
