`timescale 1ns/1ps
// Sustained throughput: stream several windows through the one-plate sieve and MEASURE cycles, so the
// candidates/cycle figure includes candidate I/O (seed) and survivor readout -- not just the compute peak.
// This pins the number that, times a board f_clk / power, gives a real candidates/joule.
module tb_sieve_stream;
    localparam int NCAND=120, N0=2, NWIN=4;
    logic clk=0; always #5 clk=~clk;
    logic rst, tick, sieve, seed_en; logic [6:0] seed_addr, raddr;
    logic [4:0] seed_phi; logic [2:0] seed_c7; logic [3:0] seed_c11, seed_c13; logic [12:0] seed_n;
    logic [4:0] phi_o; logic mark_o;
    sieve_top #(.NCAND(NCAND)) dut (.clk,.rst,.tick,.sieve,.seed_en,.seed_addr,.seed_phi,.seed_c7,
                                    .seed_c11,.seed_c13,.seed_n,.raddr,.phi_o,.mark_o);

    integer cyc=0; always @(posedge clk) cyc<=cyc+1;      // free-running cycle counter
    integer w, g, n, base, t_start, seed_cyc, filt_cyc, read_cyc, surv;
    initial begin
        rst=1; tick=0; sieve=0; seed_en=0; seed_addr=0; raddr=0;
        seed_phi=0; seed_c7=0; seed_c11=0; seed_c13=0; seed_n=0;
        @(negedge clk); @(negedge clk); rst=0;
        seed_cyc=0; filt_cyc=0; read_cyc=0; surv=0;

        for (w=0; w<NWIN; w=w+1) begin
            base = N0 + w*NCAND;
            // SEED (serial port: one candidate/cycle) -- the candidate I/O cost
            t_start=cyc;
            for (g=0; g<NCAND; g=g+1) begin
                n=base+g; @(negedge clk); seed_en=1; seed_addr=g[6:0];
                seed_phi=(n%30); seed_c7=(n%7); seed_c11=(n%11); seed_c13=(n%13); seed_n=n[12:0];
            end
            @(negedge clk); seed_en=0; seed_cyc=seed_cyc+(cyc-t_start);
            // FILTER (compute) -- one cycle for the whole batch
            t_start=cyc; @(negedge clk); sieve=1; @(negedge clk); sieve=0; filt_cyc=filt_cyc+(cyc-t_start);
            // READOUT (serial scan) -- count survivors
            t_start=cyc;
            for (g=0; g<NCAND; g=g+1) begin @(negedge clk); raddr=g[6:0]; #1; if (mark_o==1'b0) surv=surv+1; end
            read_cyc=read_cyc+(cyc-t_start);
        end

        $display("STREAM  %0d windows x %0d = %0d candidates; survivors=%0d", NWIN, NCAND, NWIN*NCAND, surv);
        $display("  cycles: seed=%0d  filter=%0d  readout=%0d  total=%0d", seed_cyc, filt_cyc, read_cyc, seed_cyc+filt_cyc+read_cyc);
        $display("  COMPUTE-PEAK    : filter is %0d cycle(s)/window -> %0d candidates / filter-cycle (fully parallel)", filt_cyc/NWIN, NCAND);
        $display("  SUSTAINED (serial 1-wide I/O): %0d candidates / %0d cycles = %0.3f cand/cycle",
                 NWIN*NCAND, seed_cyc+filt_cyc+read_cyc, real'(NWIN*NCAND)/real'(seed_cyc+filt_cyc+read_cyc));
        $display("  -> the gap is candidate I/O (seed+readout), the observe-fabric wall -- widening the port (parallel");
        $display("     seed / survivor-only readout) moves sustained toward the compute peak. Filter is never the limit.");
        $finish;
    end
endmodule
