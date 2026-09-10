// Normalize after each arithmetic tick. C^15(I)=-I, C^30(I)=+I, s=0, max lane 1.
// Width: iverilog -DGOLDEN_W=16 (default 32).
module golden_norm_tb;
`ifndef GOLDEN_W
    localparam int W = 32;
`else
    localparam int W = `GOLDEN_W;
`endif

    logic signed [8*W-1:0] q_in, q_n, acc;
    logic signed [W-1:0]   s_in, s_n, accs;
    logic                  ovf;
    // REVIEW-0061: tick includes normalize
    golden_tick #(.W(W)) u_tick (
        .q_in(q_in), .s_in(s_in), .q_out(q_n), .s_out(s_n), .ovf(ovf)
    );

    integer n, fails;
    function automatic bit is_pm_I;
        input signed [8*W-1:0] q;
        input integer sign; // +1 or -1
        begin
            is_pm_I = ($signed(q[0*W+:W])==sign) && ($signed(q[1*W+:W])==0) &&
                      ($signed(q[2*W+:W])==0) && ($signed(q[3*W+:W])==0) &&
                      ($signed(q[4*W+:W])==0) && ($signed(q[5*W+:W])==0) &&
                      ($signed(q[6*W+:W])==0) && ($signed(q[7*W+:W])==0);
        end
    endfunction

    initial begin
        fails = 0;
        acc = '0;
        acc[0*W+:W] = 1; // I at s=0
        accs = 0;
        for (n = 1; n <= 30; n = n + 1) begin
            q_in = acc; s_in = accs;
            #1;
            acc = q_n; accs = s_n;
            if (ovf !== 1'b0) begin
                $display("FAIL ovf at n=%0d", n);
                fails = fails + 1;
            end
            if (n == 15) begin
                if (!is_pm_I(acc, -1) || accs != 0) begin
                    $display("FAIL C^15 not -I s=0  s=%0d w=(%0d,%0d)",
                             accs, $signed(acc[0*W+:W]), $signed(acc[1*W+:W]));
                    fails = fails + 1;
                end
            end
            if (n == 30) begin
                if (!is_pm_I(acc, 1) || accs != 0) begin
                    $display("FAIL C^30 not +I s=0  s=%0d w=(%0d,%0d)",
                             accs, $signed(acc[0*W+:W]), $signed(acc[1*W+:W]));
                    fails = fails + 1;
                end
            end
        end
        if (fails != 0) begin
            $display("NORM: FAIL fails=%0d", fails);
            $fatal(1);
        end
        $display("NORM: C^15(I)=-I, C^30(I)=+I, s=0, W=%0d, ovf=0", W);
        $finish;
    end
endmodule
