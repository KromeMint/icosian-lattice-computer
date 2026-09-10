`timescale 1ns/1ps
module perm_cpu_tb;
    logic clk=0, rst=1, run=0, prog_we=0;
    logic [7:0]  prog_addr=0;
    logic [19:0] prog_wdata=0;
    logic [6:0]  state; logic [7:0] pc; logic halted; logic [7:0] tick_count;
    perm_cpu dut(.clk(clk),.rst(rst),.run(run),.prog_we(prog_we),
                 .prog_addr(prog_addr),.prog_wdata(prog_wdata),
                 .state(state),.pc(pc),.halted(halted),.tick_count(tick_count));
    always #5 clk=~clk;

    logic [19:0] img [0:255];
    integer i, cyc=0;
    initial begin
        $readmemh("prog.hex", img);
        // load phase (held in reset): write the 4-instruction program
        for (i=0;i<4;i=i+1) begin
            @(posedge clk); prog_we<=1'b1; prog_addr<=i[7:0]; prog_wdata<=img[i];
        end
        @(posedge clk); prog_we<=1'b0;
        // release + run
        @(posedge clk); rst<=1'b0; run<=1'b1;
        while (!halted && cyc<1000) begin @(posedge clk); cyc=cyc+1; end
        $display("HALTED=%0d state=%0d tick_count=%0d cyc=%0d", halted, state, tick_count, cyc);
        if (halted && state==7'd0 && tick_count==8'd15)
            $display("PERM_CPU_TB: PASS (group action ran to the antipode in 15 ticks, as a loaded program)");
        else
            $display("PERM_CPU_TB: FAIL");
        $finish;
    end
endmodule
