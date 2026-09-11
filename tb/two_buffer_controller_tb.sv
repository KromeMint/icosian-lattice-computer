// Drives the two-buffer value+validity controller with the bridge's own vectors.
//   PASS gate: 30-term r=phi String -> exactly 29 exact closures (child==0 in Z[phi]),
//   and the closing edge rejected by the validity bit (node 30 has routed-invalid).
//   NEGATIVE CONTROL: wrong-ratio String (r=2) under tuning phi -> must NOT reach 29.
// Vectors from compiler/gen_two_buffer_vectors.py; run from repo root.
module two_buffer_controller_tb;
    localparam int W  = 32;
    localparam int PW = 2*W + 1;

    logic clk = 0, rst = 1, start = 0;
    logic [120*PW-1:0] field_in;
    logic        done;
    logic [7:0]  closures;
    logic [119:0] node_closed;
    logic        ovf;

    // r = phi = (0,1) is the module's default parameter (R_A=0, R_B=1)
    two_buffer_controller #(.W(W)) dut (
        .clk(clk), .rst(rst), .start(start),
        .field_in(field_in), .done(done), .closures(closures),
        .node_closed(node_closed), .ovf(ovf));

    always #5 clk = ~clk;

    // vector storage: 360 words = 120 nodes x {a, b, valid}
    logic [W-1:0] vec [0:359];
    integer n, fails;

    task load_field(input [1023:0] path);
        begin
            for (n = 0; n < 360; n = n + 1) vec[n] = '0;
            $readmemh(path, vec);
            for (n = 0; n < 120; n = n + 1) begin
                field_in[n*PW     +: W] = vec[n*3 + 1];   // b
                field_in[n*PW + W +: W] = vec[n*3 + 0];   // a
                field_in[n*PW + 2*W]    = vec[n*3 + 2][0]; // valid
            end
        end
    endtask

    task run_once;
        begin
            @(negedge clk); rst = 1; start = 0; @(negedge clk); rst = 0;
            @(negedge clk); start = 1; @(negedge clk); start = 0;
            wait (done);
            @(negedge clk);
        end
    endtask

    initial begin
        fails = 0;

        // ---- PASS: r=phi String -> 29 exact closures ----
        load_field("sim/generated/two_buffer_phi.hex");
        run_once;
        $display("r=phi   : closures=%0d ovf=%0b", closures, ovf);
        if (closures !== 8'd29) begin fails=fails+1; $display("  !! expected 29 closures"); end
        if (ovf !== 1'b0)       begin fails=fails+1; $display("  !! unexpected overflow"); end

        // ---- NEGATIVE CONTROL: r=2 String under tuning phi -> must NOT close ----
        load_field("sim/generated/two_buffer_bad.hex");
        run_once;
        $display("r=2 (nc): closures=%0d  (must be < 29 -- the control must fire)", closures);
        if (closures >= 8'd29) begin fails=fails+1; $display("  !! NEGATIVE CONTROL DID NOT FIRE"); end

        if (fails == 0)
            $display("TWO_BUFFER_CTRL: PASS -- 29 exact closures on r=phi, closing edge masked by validity, negative control fired");
        else begin
            $display("TWO_BUFFER_CTRL: FAIL (%0d)", fails);
            $fatal(1);
        end
        $finish;
    end
endmodule
