// 4-wide SIMD of golden_tick. Same oracle as where_what for i=0..3.
module tick_plate_tb;
    localparam int W = 32;
    localparam int N = 4;

    logic signed [N*8*W-1:0] q_in, q_out;
    logic signed [N*W-1:0]   s_in, s_out;
    logic                    ovf;
    golden_tick_plate #(.W(W), .N(N)) dut (
        .q_in(q_in), .s_in(s_in),
        .q_out(q_out), .s_out(s_out), .ovf(ovf)
    );

    logic [31:0] verts [0:959];
    logic [7:0]  perm  [0:119];
    integer i, k, fails, dest;
    logic signed [W-1:0] got, want;

    initial begin
        fails = 0;
        $readmemh("generated/vertices.hex", verts);
        $readmemh("generated/perm.hex", perm);
        q_in = '0;
        s_in = '0;
        for (i = 0; i < N; i = i + 1) begin
            s_in[i*W +: W] = 1;
            for (k = 0; k < 8; k = k + 1)
                q_in[i*8*W + k*W +: W] = verts[i*8 + k];
        end
        #1;
        if (ovf !== 1'b0) begin
            $display("FAIL plate ovf");
            fails = fails + 1;
        end
        for (i = 0; i < N; i = i + 1) begin
            dest = perm[i];
            if (s_out[i*W +: W] !== 0 && s_out[i*W +: W] !== 1) begin
                $display("FAIL plate i=%0d s=%0d", i, s_out[i*W +: W]);
                fails = fails + 1;
            end
            for (k = 0; k < 8; k = k + 1) begin
                got  = q_out[i*8*W + k*W +: W];
                want = verts[dest*8 + k];
                if ((got <<< 1) !== (want <<< s_out[i*W +: W])) begin
                    $display("FAIL plate i=%0d lane=%0d got=%0d want=%0d",
                             i, k, got, want);
                    fails = fails + 1;
                end
            end
        end
        if (fails != 0) begin
            $display("TICK PLATE: FAIL fails=%0d", fails);
            $fatal(1);
        end
        $display("TICK PLATE: %0d-wide SIMD matches sequential oracle", N);
        $finish;
    end
endmodule
