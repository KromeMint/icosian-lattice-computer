// Runs the emulator's reference programs on golden_reg_cpu and checks the result register
// and zero-flag against the emulator (the golden model). Vectors from
// compiler/gen_reg_cpu_programs.py. Run from repo root.
module golden_reg_cpu_tb;
    localparam int W = 32, IW = 32, PA = 8;

    logic clk = 0, rst = 1, run = 0, prog_we = 0;
    logic [PA-1:0] prog_addr;
    logic [IW-1:0] prog_wdata;
    logic [PA-1:0] pc;
    logic halted, zflag, sflag_neg;
    logic signed [W-1:0] r_out_a, r_out_b;
    logic [4:0] out_sel = 0;

    golden_reg_cpu #(.W(W), .IW(IW), .PA(PA)) dut (
        .clk(clk), .rst(rst), .run(run), .prog_we(prog_we),
        .prog_addr(prog_addr), .prog_wdata(prog_wdata),
        .pc(pc), .halted(halted), .zflag(zflag), .sflag_neg(sflag_neg),
        .r_out_a(r_out_a), .r_out_b(r_out_b), .out_sel(out_sel));

    always #5 clk = ~clk;

    logic [IW-1:0] img [0:255];
    integer k, fails;

    task automatic load_run(input string fname, input integer nwords, input [4:0] oreg,
                            input signed [W-1:0] ea, input signed [W-1:0] eb, input ez,
                            input [127:0] label);
        begin
            for (k = 0; k < 256; k = k + 1) img[k] = '0;
            $readmemh(fname, img);
            @(negedge clk); rst = 1; run = 0; prog_we = 0; @(negedge clk); @(negedge clk); rst = 0;
            for (k = 0; k < nwords; k = k + 1) begin
                @(negedge clk); prog_we = 1; prog_addr = k[PA-1:0]; prog_wdata = img[k];
            end
            @(negedge clk); prog_we = 0;
            @(negedge clk); run = 1;
            k = 0;
            while (!halted && k < 100000) begin @(negedge clk); k = k + 1; end
            run = 0; out_sel = oreg; #1;
            $display("  %-10s halted=%0b reg%0d=(%0d,%0d) zflag=%0b  (exp (%0d,%0d) z=%0b)",
                     label, halted, oreg, r_out_a, r_out_b, zflag, ea, eb, ez);
            if (!halted)                 begin fails=fails+1; $display("    !! did not halt"); end
            if (r_out_a!==ea||r_out_b!==eb) begin fails=fails+1; $display("    !! result mismatch"); end
            if (zflag!==ez)              begin fails=fails+1; $display("    !! zflag mismatch"); end
        end
    endtask

    initial begin
        fails = 0;
        load_run("sim/generated/regcpu_fact.hex",    10, 1, 32'sd120, 32'sd0, 1'b1, "factorial5");
        load_run("sim/generated/regcpu_fib.hex",     13, 0, 32'sd55,  32'sd0, 1'b1, "fibonacci10");
        load_run("sim/generated/regcpu_goldphi.hex",  5, 1, 32'sd1,   32'sd1, 1'b1, "phi^2==phi+1");
        if (fails == 0)
            $display("GOLDEN_REG_CPU_TB: PASS -- factorial=120, fibonacci=55, phi^2==phi+1 exact, vs emulator");
        else begin $display("GOLDEN_REG_CPU_TB: FAIL (%0d)", fails); $fatal(1); end
        $finish;
    end
endmodule
