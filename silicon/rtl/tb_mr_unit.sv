`timescale 1ns/1ps
// Stream a curated vector through the MR consumer: primes, composites, and Carmichael numbers
// (561,1105,1729,2465,2821,6601,8911 -- Fermat-liars that trial-division-by-small-primes would miss).
// PASS = every verdict matches golden (0 false-neg, 0 false-pos). Also reports mean cycles/candidate.
module tb_mr_unit;
    logic clk=0; always #5 clk=~clk;
    logic rst, start; logic [31:0] n; logic busy, done, is_prime;
    mr_unit #(.W(32)) dut(.clk,.rst,.start,.n,.busy,.done,.is_prime);

    localparam int NV=25;
    logic [31:0] vec  [0:NV-1];
    logic        gold [0:NV-1];
    initial begin
        // primes
        vec[0]=2;        gold[0]=1;  vec[1]=3;       gold[1]=1;  vec[2]=7;        gold[2]=1;
        vec[3]=11;       gold[3]=1;  vec[4]=13;      gold[4]=1;  vec[5]=7919;     gold[5]=1;
        vec[6]=104729;   gold[6]=1;  vec[7]=1000003; gold[7]=1;  vec[8]=1299709;  gold[8]=1;
        // plain composites
        vec[9]=1;        gold[9]=0;  vec[10]=9;      gold[10]=0; vec[11]=15;      gold[11]=0;
        vec[12]=25;      gold[12]=0; vec[13]=49;     gold[13]=0; vec[14]=1000001; gold[14]=0; // 101*9901
        // Carmichael numbers (all composite; catch = MR beats small-trial)
        vec[15]=561;     gold[15]=0; vec[16]=1105;   gold[16]=0; vec[17]=1729;    gold[17]=0;
        vec[18]=2465;    gold[18]=0; vec[19]=2821;   gold[19]=0; vec[20]=6601;    gold[20]=0;
        vec[21]=8911;    gold[21]=0;
        // more primes near our window ceiling
        vec[22]=2999999; gold[22]=1; // prime (golden-checked)
        vec[23]=3000017; gold[23]=1; vec[24]=5999993; gold[24]=1;
    end

    integer i, fails, total_cyc, c;
    initial begin
        rst=1; start=0; repeat(3) @(negedge clk); rst=0; @(negedge clk);
        fails=0; total_cyc=0;
        for (i=0;i<NV;i++) begin
            n=vec[i]; start=1; @(negedge clk); start=0;
            c=0; while(!done) begin @(negedge clk); c=c+1; end
            total_cyc = total_cyc + c;
            if (is_prime !== gold[i]) begin
                fails=fails+1;
                $display("  MISMATCH n=%0d  got=%0b exp=%0b", vec[i], is_prime, gold[i]);
            end
            @(negedge clk);
        end
        $display("MR finder: %0d/%0d correct  (0 FN/0 FP: %s)  mean cycles/candidate = %0d",
                 NV-fails, NV, (fails==0)?"YES":"NO", total_cyc/NV);
        $display("MR-CONSUMER %s", (fails==0)?"PASS":"FAIL");
        $finish;
    end
endmodule
