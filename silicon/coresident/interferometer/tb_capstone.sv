`timescale 1ns/1ps
// Prove the capstone: N golden datums (carrier vertices) transported by the ARITHMETIC tick. Seed vertices
// 0..N-1; RUN 15 -> each datum == -(seed) (the fold C^15=-I, in the VALUE); RUN 15 more -> each == +(seed)
// (recall C^30=I). Value compare per golden coord at a common denominator (coord/2^s; 1,phi Q-independent).
module tb_capstone;
    localparam int W=32, N=8;
    logic clk=0; always #5 clk=~clk;
    logic rst; logic [1:0] mode; logic we; logic [$clog2(N)-1:0] waddr, raddr;
    logic signed [8*W-1:0] wq; logic signed [W-1:0] ws; logic signed [8*W-1:0] rq; logic signed [W-1:0] rs;
    capstone_top #(.W(W), .N(N)) dut (.clk,.rst,.mode,.we,.waddr,.wq,.ws,.raddr,.rq,.rs);

    logic signed [15:0] mem [0:1079];
    logic signed [8*W-1:0] seedq [0:N-1];
    logic signed [8*W-1:0] q15 [0:N-1], q30 [0:N-1]; logic signed [W-1:0] s15 [0:N-1], s30 [0:N-1];
    integer k, c, n, fold_bad, recall_bad; longint lhs, rhs;
    function automatic longint cd(input logic signed [8*W-1:0] v, input int c); cd=$signed(v[c*W +: W]); endfunction

    initial begin
        $readmemh("machine_init.hex", mem);
        for (k=0;k<N;k=k+1) for (c=0;c<8;c=c+1) seedq[k][c*W +: W] = $signed(mem[k*9 + c]);
        rst=1; mode=0; we=0; waddr=0; raddr=0; wq=0; ws=0;
        @(negedge clk); @(negedge clk); rst=0;
        // WRITE each node its vertex datum (scale 0)
        for (k=0;k<N;k=k+1) begin @(negedge clk); mode=1; we=1; waddr=k[$clog2(N)-1:0]; wq=seedq[k]; ws='0; end
        @(negedge clk); mode=0; we=0;
        // RUN 15 -> the fold
        for (n=1;n<=15;n=n+1) begin @(negedge clk); mode=2; end
        @(negedge clk); mode=0;
        for (k=0;k<N;k=k+1) begin @(negedge clk); raddr=k[$clog2(N)-1:0]; #1; q15[k]=rq; s15[k]=rs; end
        // RUN 15 more -> recall
        for (n=16;n<=30;n=n+1) begin @(negedge clk); mode=2; end
        @(negedge clk); mode=0;
        for (k=0;k<N;k=k+1) begin @(negedge clk); raddr=k[$clog2(N)-1:0]; #1; q30[k]=rq; s30[k]=rs; end

        fold_bad=0; recall_bad=0;
        for (k=0;k<N;k=k+1) for (c=0;c<8;c=c+1) begin
            begin integer M; M=(s15[k]>0)?s15[k]:0;
                lhs = cd(q15[k],c) <<< (M-s15[k]); rhs = -(cd(seedq[k],c) <<< M);
                if (lhs !== rhs) fold_bad=fold_bad+1; end
            begin integer M; M=(s30[k]>0)?s30[k]:0;
                lhs = cd(q30[k],c) <<< (M-s30[k]); rhs =  (cd(seedq[k],c) <<< M);
                if (lhs !== rhs) recall_bad=recall_bad+1; end
        end
        $display("CAPSTONE  %0d golden datums transported by the arithmetic tick (one C).", N);
        $display("  FOLD  (t=15, value == -seed): coord mismatches = %0d / %0d", fold_bad, N*8);
        $display("  RECALL(t=30, value == +seed): coord mismatches = %0d / %0d", recall_bad, N*8);
        $display("VERDICT: %s -- WHERE=WHAT in one C: memory (recall) and compute (the arithmetic fold) co-resident, value-exact.",
                 (fold_bad==0 && recall_bad==0)?"PASS":"FAIL");
        $finish;
    end
endmodule
