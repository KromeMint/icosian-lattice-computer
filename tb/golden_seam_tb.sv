module golden_seam_tb;
    logic signed [15:0] a, b;
    logic signed [15:0] aa, bb, ar, br;
    integer i, j;
    golden_seam dut(.a_in(a), .b_in(b), .a_across(aa), .b_across(bb),
                    .a_back(ar), .b_back(br));
    initial begin
        for (i = -8; i <= 8; i = i + 1)
            for (j = -8; j <= 8; j = j + 1) begin
                a = i; b = j; #1;
                if (ar !== a || br !== b) begin
                    $display("FAIL a=%0d b=%0d across=(%0d,%0d) back=(%0d,%0d)",
                             a,b,aa,bb,ar,br);
                    $fatal(1);
                end
            end
        $display("GOLDEN SEAM: 289 exact round-trips passed");
        $finish;
    end
endmodule

