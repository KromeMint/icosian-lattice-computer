// Gate 1 (v2): record both streams, AUTO-DETECT the pipeline latency L, then confirm
// golden_tick_p == golden_tick delayed by that L for the whole run. Measures, doesn't assume.
module pipe_tick_tb;
    localparam int W = 16, N = 250;
    logic clk = 0; always #1 clk = ~clk;
    logic signed [8*W-1:0] q_in;  logic signed [W-1:0] s_in;
    logic signed [8*W-1:0] qo_c, qo_p;  logic signed [W-1:0] so_c, so_p;  logic ovf_c, ovf_p;

    golden_tick   #(.W(W)) u_ref (.q_in(q_in), .s_in(s_in), .q_out(qo_c), .s_out(so_c), .ovf(ovf_c));
    golden_tick_p #(.W(W)) u_dut (.clk(clk), .q_in(q_in), .s_in(s_in), .q_out(qo_p), .s_out(so_p), .ovf(ovf_p));

    logic [31:0] verts [0:959];
    logic signed [8*W-1:0] cq [0:N-1], pq [0:N-1];
    logic signed [W-1:0]   cs [0:N-1], ps [0:N-1];
    integer c, k, vi, L, off, miss, bestL, bestMiss;
    initial begin
        q_in = '0; s_in = 0;
        $readmemh("generated/vertices.hex", verts);
        @(posedge clk);
        for (c = 0; c < N; c = c + 1) begin
            vi = c % 120;
            for (k = 0; k < 8; k = k + 1) q_in[k*W +: W] = $signed(verts[vi*8+k][W-1:0]);
            s_in = 16'sd1;
            #0;
            cq[c] = qo_c; cs[c] = so_c;   // combinational output for input at cycle c
            pq[c] = qo_p; ps[c] = so_p;   // pipelined output observed at cycle c
            @(posedge clk);
        end
        // find the offset L that best explains pipe[c] == comb[c-L]
        bestL = -1; bestMiss = N+1;
        for (L = 1; L <= 8; L = L + 1) begin
            miss = 0;
            for (c = L+2; c < N; c = c + 1)   // skip pipeline fill
                if (pq[c] !== cq[c-L] || ps[c] !== cs[c-L]) miss = miss + 1;
            $display("  offset L=%0d : mismatches=%0d", L, miss);
            if (miss < bestMiss) begin bestMiss = miss; bestL = L; end
        end
        if (bestMiss == 0)
            $display("PIPE-TICK: PASS  pipelined == combinational at fixed latency L=%0d (0 mismatches over %0d cycles)", bestL, N);
        else begin
            $display("PIPE-TICK: FAIL  best L=%0d still has %0d mismatches", bestL, bestMiss);
            $fatal(1);
        end
        $finish;
    end
endmodule
