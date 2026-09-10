// Dump golden_machine's rd_q/rd_s for all 120 nodes after 15 scans (C^15 = -I),
// in the same 128-bit hex packing the silicon ILA captured. Ground-truth reference.
module dump15_tb;
    localparam int W = 16;
    logic clk = 0, rst, load_I = 0, start = 0, busy, done, ovf;
    logic [4:0] nscans, scans_done;
    logic [6:0] rd_idx;
    logic signed [8*W-1:0] rd_q;
    logic signed [W-1:0]   rd_s;
    golden_machine #(.W(W)) u (
        .clk(clk), .rst(rst), .load_I(load_I), .start(start), .nscans(nscans),
        .busy(busy), .done(done), .ovf(ovf),
        .rd_idx(rd_idx), .rd_q(rd_q), .rd_s(rd_s), .scans_done(scans_done));
    always #1 clk = ~clk;
    integer i, guard;
    initial begin
        rst = 1; nscans = 0; rd_idx = 0;
        repeat (4) @(posedge clk);
        rst = 0; @(posedge clk);
        nscans = 5'd15; start = 1; @(posedge clk); start = 0;
        guard = 0;
        while (!done && guard < 5000) begin @(posedge clk); guard = guard + 1; end
        @(posedge clk);
        for (i = 0; i < 120; i = i + 1) begin
            rd_idx = i[6:0];
            @(posedge clk); #0;
            $display("EXP %0d %032x %04x", i, rd_q, rd_s);
        end
        $finish;
    end
endmodule
