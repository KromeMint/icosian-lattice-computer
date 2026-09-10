// WHERE = WHAT. One arithmetic tick on each of 120 carrier vertices
// must land on the permutation destination (same C, same generator).
// Vertices stored over 2 (s=1). After C: s=3, numerators = 4 * dest.
// Width: iverilog -DGOLDEN_W=16 (default 32).
module where_what_tb;
`ifndef GOLDEN_W
    localparam int W = 32;
`else
    localparam int W = `GOLDEN_W;
`endif
    localparam int N = 120;

    logic signed [8*W-1:0] q_in, q_out;
    logic signed [W-1:0]   s_in, s_out;
    logic                  ovf;
    golden_tick #(.W(W)) dut (
        .q_in(q_in), .s_in(s_in),
        .q_out(q_out), .s_out(s_out), .ovf(ovf)
    );

    localparam int VSZ = 960;
    logic [31:0] verts [0:VSZ-1];
    logic [31:0] expm  [0:VSZ-1];
    logic [7:0]  perm  [0:N-1];

    integer i, k, fails, dest;
    logic signed [W-1:0] got, want;

    initial begin
        fails = 0;
        $readmemh("generated/vertices.hex", verts);
        $readmemh("generated/perm.hex", perm);
        s_in = 1;
        for (i = 0; i < N; i = i + 1) begin
            q_in = '0;
            for (k = 0; k < 8; k = k + 1)
                q_in[k*W +: W] = verts[i*8 + k];
            #1;
            dest = perm[i];
            if (ovf !== 1'b0) begin
                $display("FAIL i=%0d ovf", i);
                fails = fails + 1;
            end
            // value equality: q_out / 2^{s_out} == dest / 2
            if (s_out !== 0 && s_out !== 1) begin
                $display("FAIL i=%0d unexpected s=%0d", i, s_out);
                fails = fails + 1;
            end
            for (k = 0; k < 8; k = k + 1) begin
                got  = q_out[k*W +: W];
                want = verts[dest*8 + k];
                if ((got <<< 1) !== (want <<< s_out)) begin
                    $display("FAIL i=%0d dest=%0d lane=%0d got=%0d s=%0d destn=%0d",
                             i, dest, k, got, s_out, want);
                    fails = fails + 1;
                end
            end
        end
        if (fails != 0) begin
            $display("WHERE=WHAT: FAIL fails=%0d / 120", fails);
            $fatal(1);
        end
        $display("WHERE=WHAT: 120/120 arithmetic ticks match perm C  W=%0d", W);
        $display("  value-equal dest (s 0 or 1 after norm)  ovf=0");
        $finish;
    end
endmodule
