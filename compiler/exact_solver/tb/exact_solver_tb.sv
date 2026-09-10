`timescale 1ns/1ps
module exact_solver_tb;
    localparam int W=16;
    logic signed [W-1:0] p, q;
    logic [1:0] status;
    logic signed [W+2:0] X0a,X0b,X1a,X1b;
    logic valid;
    exact_solver #(.W(W)) dut(.p(p),.q(q),.status(status),
        .X0a(X0a),.X0b(X0b),.X1a(X1a),.X1b(X1b),.valid(valid));

    integer fails=0;
    task check(input signed [W-1:0] pp, qq, input [1:0] st,
               input integer x0a,x0b,x1a,x1b, input vld, input [127:0] name);
        begin
            p=pp; q=qq; #2;
            $display("  %-20s p=%0d q=%0d -> status=%0d X0=(%0d,%0d) X1=(%0d,%0d) valid=%0b",
                     name,pp,qq,status,X0a,X0b,X1a,X1b,valid);
            if (status!==st) begin fails=fails+1; $display("    !! status exp %0d",st); end
            if (st<2) begin
                if (X0a!==x0a||X0b!==x0b||X1a!==x1a||X1b!==x1b) begin fails=fails+1; $display("    !! roots exp X0=(%0d,%0d) X1=(%0d,%0d)",x0a,x0b,x1a,x1b); end
                if (valid!==vld) begin fails=fails+1; $display("    !! valid exp %0b",vld); end
            end
        end
    endtask
    initial begin
        $display("EXACT SOLVER — x^2 = p*x + q  (roots reported as X=2x, so x=X/2)");
        // x^2 = 1 + x  -> phi ; X0=(0,2)=2phi -> x0=phi ; X1=(2,-2) -> x1=1-phi
        check(1, 1, 1, 0,2, 2,-2, 1, "x^2=x+1  (phi)");
        // x^2 = 5x - 6 -> {2,3}
        check(5,-6, 0, 4,0, 6,0, 1, "x^2=5x-6 ({2,3})");
        // x^2 = 3x - 1 -> (3+-sqrt5)/2 golden
        check(3,-1, 1, 2,2, 4,-2, 1, "x^2=3x-1 (golden)");
        // x^2 = 7x - 12 -> {3,4}
        check(7,-12,0, 6,0, 8,0, 1, "x^2=7x-12 ({3,4})");
        // x^2 = 2  -> sqrt2, no rep in Q(sqrt5)
        check(0, 2, 2, 0,0, 0,0, 0, "x^2=2   (no-rep)");
        // x^2 = -1 -> open/malformed
        check(0,-1, 3, 0,0, 0,0, 0, "x^2=-1  (open)");
        if (fails==0) $display("EXACT_SOLVER_TB: PASS (field-test + roots + fold + on-chip verify)");
        else          $display("EXACT_SOLVER_TB: FAIL (%0d)", fails);
        $finish;
    end
endmodule
