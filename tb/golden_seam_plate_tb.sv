// 12-node 108-integer seam. Round-trip must be bit-exact.
// Documented pair examples from Golden_Seam_and_Pipeline.docx.
module golden_seam_plate_tb;
    localparam int W = 16;
    localparam int N = 12;
    localparam int NW = 9*W;
    localparam int PW = N*NW;

    logic signed [PW-1:0] din, across, back;
    logic ovf;
    integer n, c, i, j, fails, passes;
    integer ia, ib, oa, ob;

    golden_seam_plate #(.W(W), .N(N)) dut (
        .state_in(din),
        .state_across(across),
        .state_back(back),
        .ovf(ovf)
    );

    function automatic signed [W-1:0] getw;
        input signed [PW-1:0] bus;
        input integer node;
        input integer word;
        begin
            getw = bus[node*NW + word*W +: W];
        end
    endfunction

    task automatic setw;
        input integer node;
        input integer word;
        input integer val;
        begin
            din[node*NW + word*W +: W] = val[W-1:0];
        end
    endtask

    task automatic clear;
        integer k;
        begin
            din = '0;
        end
    endtask

    task automatic check_back;
        input string tag;
        begin
            #1;
            if (back !== din) begin
                $display("FAIL %s back != in", tag);
                fails = fails + 1;
            end else begin
                passes = passes + 1;
            end
        end
    endtask

    // Forward of one pair: (a,b) -> (a, a-b)
    task automatic check_across_pair;
        input integer node;
        input integer comp;
        input integer a;
        input integer b;
        input string tag;
        begin
            ia = getw(across, node, 2*comp);
            ib = getw(across, node, 2*comp+1);
            if ($signed(ia) != a || $signed(ib) != (a-b)) begin
                $display("FAIL %s across got (%0d,%0d) want (%0d,%0d)",
                         tag, $signed(ia), $signed(ib), a, a-b);
                fails = fails + 1;
            end else begin
                passes = passes + 1;
            end
        end
    endtask

    initial begin
        fails = 0;
        passes = 0;

        // 1. Documented examples on every node, component 0, scale 0.
        begin
            integer ea[0:3];
            integer eb[0:3];
            ea[0]=1;  eb[0]=0;
            ea[1]=3;  eb[1]=5;
            ea[2]=-2; eb[2]=7;
            ea[3]=0;  eb[3]=1;
            for (n = 0; n < N; n = n + 1)
                for (i = 0; i < 4; i = i + 1) begin
                    clear();
                    setw(n, 0, ea[i]);
                    setw(n, 1, eb[i]);
                    #1;
                    check_across_pair(n, 0, ea[i], eb[i], "doc-ex");
                    check_back("doc-ex");
                end
        end

        // 2. 289-grid on every node × every component; other words stay 0.
        for (n = 0; n < N; n = n + 1)
            for (c = 0; c < 4; c = c + 1)
                for (i = -8; i <= 8; i = i + 1)
                    for (j = -8; j <= 8; j = j + 1) begin
                        clear();
                        setw(n, 2*c,   i);
                        setw(n, 2*c+1, j);
                        #1;
                        if (back !== din) begin
                            $display("FAIL grid n=%0d c=%0d a=%0d b=%0d", n,c,i,j);
                            fails = fails + 1;
                            $fatal(1);
                        end
                        ia = getw(across, n, 2*c);
                        ib = getw(across, n, 2*c+1);
                        if ($signed(ia) != i || $signed(ib) != (i-j)) begin
                            $display("FAIL grid-across n=%0d c=%0d (%0d,%0d)->(%0d,%0d) want (%0d,%0d)",
                                     n,c,i,j,$signed(ia),$signed(ib),i,i-j);
                            fails = fails + 1;
                            $fatal(1);
                        end
                        passes = passes + 1;
                    end

        // 3. Scale passthrough: s = n+1, pairs zero, all twelve nodes at once.
        clear();
        for (n = 0; n < N; n = n + 1)
            setw(n, 8, n+1);
        #1;
        for (n = 0; n < N; n = n + 1) begin
            if (getw(across, n, 8) !== (n+1) || getw(back, n, 8) !== (n+1)) begin
                $display("FAIL scale node %0d", n);
                fails = fails + 1;
            end else begin
                passes = passes + 1;
            end
        end
        if (back !== din) begin
            $display("FAIL scale packed back");
            fails = fails + 1;
        end

        // 4. Independence: one pair live on node 3 component 2; others stay 0.
        clear();
        setw(3, 4, 3);
        setw(3, 5, 5);
        setw(3, 8, 9);
        #1;
        check_across_pair(3, 2, 3, 5, "indep");
        if (getw(across, 3, 8) !== 9) begin
            $display("FAIL indep scale");
            fails = fails + 1;
        end
        for (n = 0; n < N; n = n + 1)
            for (c = 0; c < 4; c = c + 1)
                if (n != 3 || c != 2) begin
                    if (getw(across, n, 2*c) !== 0 || getw(across, n, 2*c+1) !== 0) begin
                        $display("FAIL leak n=%0d c=%0d", n, c);
                        fails = fails + 1;
                    end
                end
        if (back !== din) begin
            $display("FAIL indep back");
            fails = fails + 1;
        end else begin
            passes = passes + 1;
        end

        // 5. SPEC-0039: W_seam = W_in+1. Grid must not overflow.
        //    Full-range a-b that does not fit signed W must raise ovf.
        clear();
        setw(0, 0, 8);
        setw(0, 1, -8);
        #1;
        if (ovf !== 1'b0) begin
            $display("FAIL ovf on |a|,|b|<=8");
            fails = fails + 1;
        end else begin
            passes = passes + 1;
        end
        clear();
        setw(0, 0, 32767);
        setw(0, 1, -1);
        #1;
        if (ovf !== 1'b1) begin
            $display("FAIL ovf silent on 32767-(-1)=32768");
            fails = fails + 1;
        end else begin
            passes = passes + 1;
        end

        if (fails != 0) begin
            $display("SEAM PLATE: FAIL fails=%0d passes=%0d", fails, passes);
            $fatal(1);
        end
        $display("GOLDEN SEAM PLATE: 12 nodes x 9 ints, W=%0d", W);
        $display("  289-grid x 12 x 4 pairs exact");
        $display("  4 documented examples x 12 nodes exact");
        $display("  scale passthrough exact");
        $display("  no cross-component leak");
        $display("  passes=%0d  (node n = arch index 107+n)", passes);
        $finish;
    end
endmodule
