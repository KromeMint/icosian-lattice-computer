`timescale 1ns/1ps
// Silicon top for the RECURRENCE sieve: PS supplies pl_clk0/pl_resetn0; the core self-seeds from FF-INIT
// (no reset-pulse dependency), a `go` pulse a few cycles after config starts the tick run, and the survivor
// count + XOR-index checksum go to the ILA. Window [2,8642) (289 ticks) -> expect count=1664, chk=0x086f.
// Only 8 resident spoke-cells -> tiny, memory-safe build; the window is a tick count, not a synthesized size.
module sieve_recur_top;
    localparam int N0=2, NMAX=8642, NTICKS=289;

    wire clk, resetn;
    bd_wrapper u_ps (.pl_clk0(clk), .pl_resetn0(resetn));
    wire rst = ~resetn;

    logic [7:0] wct;                       // powers up 0; go asserts a few cycles after config
    wire go = (wct >= 8'd20);
    always_ff @(posedge clk) begin
        if (rst) wct <= 8'd0;
        else if (wct < 8'd21) wct <= wct + 8'd1;
    end

    wire [13:0] count; wire [15:0] chk; wire done;
    sieve_recur_core #(.N0(N0), .NMAX(NMAX), .NTICKS(NTICKS)) u_core
        (.clk(clk), .rst(rst), .go(go), .count(count), .chk(chk), .done(done));

    wire [31:0] probe0 = {1'b0, done, chk, count};   // {pad, done, chk[15:0], count[13:0]}
    ila_0 u_ila (.clk(clk), .probe0(probe0));
endmodule
