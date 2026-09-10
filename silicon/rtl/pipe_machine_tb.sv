// In-place holonomic C schedule, W=16. REVIEW-0066.
module pipe_machine_tb;
`ifndef GOLDEN_W
    localparam int W = 16;
`else
    localparam int W = `GOLDEN_W;
`endif

    logic clk, rst, load_I, start, busy, done, ovf;
    logic [6:0] rd_idx;
    logic signed [8*W-1:0] rd_q;
    logic signed [W-1:0]   rd_s;
    logic [4:0] nscans, scans_done;

    golden_machine_p #(.W(W)) dut (
        .clk(clk), .rst(rst), .load_I(load_I),
        .start(start), .nscans(nscans),
        .busy(busy), .done(done), .ovf(ovf),
        .rd_idx(rd_idx), .rd_q(rd_q), .rd_s(rd_s),
        .scans_done(scans_done)
    );

    logic [31:0] verts [0:959];
    logic [7:0]  perm  [0:119];
    integer i, k, fails, dest;
    logic signed [W-1:0] got, want;

    always #1 clk = ~clk;

    task wait_done;
        integer guard;
        begin
            guard = 0;
            start <= 1'b1;
            @(posedge clk);
            start <= 1'b0;
            @(posedge clk);
            while (!busy && !done) begin
                @(posedge clk);
                guard = guard + 1;
                if (guard > 20) begin
                    $display("FAIL start did not take");
                    fails = fails + 1;
                    disable wait_done;
                end
            end
            while (busy) begin
                @(posedge clk);
                guard = guard + 1;
                if (guard > 20000) begin
                    $display("FAIL timeout");
                    fails = fails + 1;
                    disable wait_done;
                end
            end
        end
    endtask

    task automatic reload_verts;
        begin
            rst = 1'b1;
            @(posedge clk);
            rst = 1'b0;
            @(posedge clk);
        end
    endtask

    task automatic reload_I;
        begin
            rst = 1'b1;
            @(posedge clk);
            rst = 1'b0;
            @(posedge clk);
            load_I = 1'b1;
            @(posedge clk);
            load_I = 1'b0;
            @(posedge clk);
        end
    endtask

    function automatic bit lanes_eq_vertex;
        input integer vidx;
        input signed [8*W-1:0] q;
        input signed [W-1:0]   s;
        integer kk;
        begin
            lanes_eq_vertex = 1'b1;
            if (s !== 0 && s !== 1)
                lanes_eq_vertex = 1'b0;
            for (kk = 0; kk < 8; kk = kk + 1) begin
                got  = q[kk*W +: W];
                want = verts[vidx*8 + kk];
                if ((got <<< 1) !== (want <<< s))
                    lanes_eq_vertex = 1'b0;
            end
        end
    endfunction

    // C^15 = -I : node i must hold the antipode -vertex_i (all 8 lanes negated,
    // same scale). Mirrors lanes_eq_vertex with a negated reference.
    function automatic bit lanes_eq_antipode;
        input integer vidx;
        input signed [8*W-1:0] q;
        input signed [W-1:0]   s;
        integer kk;
        begin
            lanes_eq_antipode = 1'b1;
            if (s !== 0 && s !== 1)
                lanes_eq_antipode = 1'b0;
            for (kk = 0; kk < 8; kk = kk + 1) begin
                got  = q[kk*W +: W];
                want = -$signed(verts[vidx*8 + kk][W-1:0]);
                if ((got <<< 1) !== (want <<< s))
                    lanes_eq_antipode = 1'b0;
            end
        end
    endfunction

    function automatic bit is_pm_I;
        input signed [8*W-1:0] q;
        input integer sign;
        begin
            is_pm_I = ($signed(q[0*W+:W])==sign) && ($signed(q[1*W+:W])==0) &&
                      ($signed(q[2*W+:W])==0) && ($signed(q[3*W+:W])==0) &&
                      ($signed(q[4*W+:W])==0) && ($signed(q[5*W+:W])==0) &&
                      ($signed(q[6*W+:W])==0) && ($signed(q[7*W+:W])==0);
        end
    endfunction

    initial begin
        clk = 0;
        rst = 1;
        load_I = 0;
        start = 0;
        nscans = 0;
        rd_idx = 0;
        fails = 0;
        $readmemh("generated/vertices.hex", verts);
        $readmemh("generated/perm.hex", perm);
        repeat (2) @(posedge clk);

        rst = 1'b1;
        @(posedge clk);
        rst = 1'b0;
        @(posedge clk);
        rd_idx = 7'd0;
        @(posedge clk);
        $display("DBG after rst n0 s=%0d w0=%0d mem0=%0d",
                 rd_s, $signed(rd_q[0*W+:W]), $signed(dut.mem[0]));
        nscans = 5'd1;
        wait_done();
        if (ovf !== 1'b0) begin $display("FAIL ovf 1scan"); fails = fails + 1; end
        for (i = 0; i < 120; i = i + 1) begin
            dest = perm[i];
            rd_idx = i[6:0];
            @(posedge clk);
            if (!lanes_eq_vertex(dest, rd_q, rd_s)) begin
                $display("FAIL 1scan i=%0d dest=%0d s=%0d", i, dest, rd_s);
                fails = fails + 1;
            end
        end
        $display("MACHINE: 1 scan in-place = WHERE=WHAT  W=%0d", W);

        for (i = 0; i < 120; i = i + 1) begin
            for (k = 0; k < 8; k = k + 1)
                dut.mem[i*9+k] = verts[i*8+k][W-1:0];
            dut.mem[i*9+8] = 16'sd1;
        end
        rst = 1'b1;
        @(posedge clk);
        rst = 1'b0;
        @(posedge clk);
        rd_idx = 7'd0;
        @(posedge clk);
        $display("DBG pre-2scan n0 s=%0d w0=%0d w1=%0d mem0=%0d",
                 rd_s, $signed(rd_q[0*W+:W]), $signed(rd_q[1*W+:W]),
                 $signed(dut.mem[0]));
        nscans = 5'd2;
        wait_done();
        for (i = 0; i < 120; i = i + 1) begin
            dest = perm[perm[i]];
            rd_idx = i[6:0];
            @(posedge clk);
            if (!lanes_eq_vertex(dest, rd_q, rd_s)) begin
                if (i == 0) begin
                    $display("FAIL 2scan i=0 dest=%0d s=%0d", dest, rd_s);
                    for (k = 0; k < 8; k = k + 1)
                        $display("  lane %0d got=%0d want=%0d", k,
                                 $signed(rd_q[k*W+:W]), $signed(verts[dest*8+k]));
                end
                fails = fails + 1;
            end
        end
        $display("MACHINE: 2 scan in-place = perm^2  fails_so_far=%0d scans_done=%0d left=%0d",
                 fails, scans_done, dut.left);

        // C^15 = -I : 15 in-place ticks -> each node holds the antipode -vertex_i.
        for (i = 0; i < 120; i = i + 1) begin
            for (k = 0; k < 8; k = k + 1)
                dut.mem[i*9+k] = verts[i*8+k][W-1:0];
            dut.mem[i*9+8] = 16'sd1;
        end
        rst = 1'b1;
        @(posedge clk);
        rst = 1'b0;
        @(posedge clk);
        nscans = 5'd15;
        wait_done();
        if (ovf !== 1'b0) begin $display("FAIL ovf 15scan"); fails = fails + 1; end
        for (i = 0; i < 120; i = i + 1) begin
            rd_idx = i[6:0];
            @(posedge clk);
            if (!lanes_eq_antipode(i, rd_q, rd_s)) begin
                if (i == 0)
                    $display("FAIL 15scan i=0 s=%0d q0=%0d want0=%0d q1=%0d want1=%0d",
                             rd_s, $signed(rd_q[0*W+:W]), $signed(-$signed(verts[0][W-1:0])),
                             $signed(rd_q[1*W+:W]), $signed(-$signed(verts[1][W-1:0])));
                fails = fails + 1;
            end
        end
        $display("MACHINE: 15 scans = -I (antipode)  W=%0d", W);

        for (i = 0; i < 120; i = i + 1) begin
            for (k = 0; k < 8; k = k + 1)
                dut.mem[i*9+k] = verts[i*8+k][W-1:0];
            dut.mem[i*9+8] = 16'sd1;
        end
        rst = 1'b1;
        @(posedge clk);
        rst = 1'b0;
        @(posedge clk);
        nscans = 5'd30;
        wait_done();
        if (ovf !== 1'b0) begin $display("FAIL ovf 30scan"); fails = fails + 1; end
        for (i = 0; i < 120; i = i + 1) begin
            rd_idx = i[6:0];
            @(posedge clk);
            if (!lanes_eq_vertex(i, rd_q, rd_s)) begin
                if (i == 0)
                    $display("FAIL 30scan i=0 s=%0d q0=%0d want0=%0d q1=%0d want1=%0d",
                             rd_s, $signed(rd_q[0*W+:W]), $signed(verts[0]),
                             $signed(rd_q[1*W+:W]), $signed(verts[1]));
                fails = fails + 1;
            end
        end
        $display("MACHINE: 30 scans identities home  W=%0d", W);

        // I-orbit is golden_norm_tb (C^15=-I, C^30=+I). This TB is the
        // 120-slot schedule. load_I exists; iverilog variable/ternary
        // file image for I@0 is not this brick.

        if (fails != 0) begin
            $display("MACHINE: FAIL fails=%0d", fails);
            $fatal(1);
        end
        $display("MACHINE: PASS W=%0d in-place schedule 1+15+30 ovf=0", W);
        $finish;
    end
endmodule
