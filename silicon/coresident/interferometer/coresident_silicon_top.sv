`timescale 1ns/1ps
// Silicon harness for the four-CPU co-resident complex. PS supplies the clock. A tiny loader FSM
// writes the four baked programs into the CPUs (no-OS, no VIO), then asserts run. A NARROW ILA
// captures the 32-bit status word (verdicts + a few result bits, not full states).
//   perm_fwd.hex / perm_inv.hex -> the forward/inverse perm_cpu pair
//   tick.hex -> tick_cpu ;  prog_fact.hex -> reg_cpu (factorial)
//   status[0]=compose_ok [1]=perm_sticky [3:2]=perm A/B halted [4]=tick z [5]=tick halted
//   [14:8]=perm r0_A [22:15]=tick diff [7:6]=reg halted/z [31:23]=reg result low9
module coresident_silicon_top;
    wire clk, resetn;
    bd_wrapper u_ps (.pl_clk0(clk), .pl_resetn0(resetn));
    wire rst = ~resetn;

    logic [31:0] fwd_rom[0:15], inv_rom[0:15], tick_rom[0:15], reg_rom[0:15];
    initial begin
        $readmemh("perm_fwd.hex", fwd_rom);
        $readmemh("perm_inv.hex", inv_rom);
        $readmemh("tick.hex",     tick_rom);
        $readmemh("prog_fact.hex",reg_rom);
    end

    // loader FSM: after reset, write 16 words to all four CPUs, then run
    logic [4:0] ld; logic loading, run;
    always_ff @(posedge clk) begin
        if (rst)          begin ld<=5'd0; loading<=1'b1; run<=1'b0; end
        else if (loading) begin
            if (ld==5'd16) begin loading<=1'b0; run<=1'b1; end
            else ld<=ld+5'd1;
        end
    end
    wire we = loading & (ld < 5'd16);
    wire [7:0] paddr = {4'd0, ld[3:0]};
    wire [31:0] status;

    coresident_complex #(.NB(7),.IW(32),.PA(8),.W(32)) u_cc (
        .clk(clk), .rst(rst), .run(run),
        .pa_we(we), .pa_addr(paddr), .pa_wdata(fwd_rom [ld[3:0]]),
        .pb_we(we), .pb_addr(paddr), .pb_wdata(inv_rom [ld[3:0]]),
        .tk_we(we), .tk_addr(paddr), .tk_wdata(tick_rom[ld[3:0]]),
        .rg_we(we), .rg_addr(paddr), .rg_wdata(reg_rom [ld[3:0]]),
        .rg_out_sel(5'd1),
        .status(status));

    ila_0 u_ila (.clk(clk), .probe0(status));
endmodule
