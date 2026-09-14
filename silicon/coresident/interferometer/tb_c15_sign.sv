`timescale 1ns/1ps
// Sign C^15 = -I on the ARITHMETIC tick golden_tick (g5 q g6, normalized) -- no board; verilator is
// bit-identical to silicon for exact logic. Seed a carrier vertex q0 (machine_init.hex), clock the tick
// iterator, and check the VALUE: C^15(q0) = -q0 (the fold), C^30(q0) = +q0. Value compare is per golden
// coord (each datum coord/2^s; 1 and phi Q-independent -> compare coefficient-wise), cross-multiplied by
// the two scales. The corpus's "walk scan 15 vs negation" on the normalized (exact) path.
module tb_c15_sign;
    localparam int W=32, K=5;
    logic clk=0; always #5 clk=~clk;
    logic load; logic signed [8*W-1:0] q_in; logic signed [W-1:0] s_in;
    logic signed [8*W-1:0] q; logic signed [W-1:0] s;
    tick_iter #(.W(W)) u (.clk, .load, .q_in, .s_in, .q, .s);

    logic signed [15:0] mem [0:1079];
    logic signed [8*W-1:0] q0; logic signed [W-1:0] s15, s30;
    logic signed [8*W-1:0] q15, q30;
    integer c, n, neg_bad, id_bad; longint lhs, rhs;
    function automatic longint cd(input logic signed [8*W-1:0] v, input int c); cd = $signed(v[c*W +: W]); endfunction

    initial begin
        $readmemh("machine_init.hex", mem);
        for (c=0;c<8;c=c+1) q0[c*W +: W] = $signed(mem[K*9 + c]);
        s_in = '0; q_in = q0; load = 1;
        @(negedge clk); load = 0;                     // seeded; each negedge->posedge applies one tick
        for (n=1;n<=15;n=n+1) @(negedge clk);
        q15 = q; s15 = s;
        for (n=16;n<=30;n=n+1) @(negedge clk);
        q30 = q; s30 = s;
        $display("C^15 signing on golden_tick, vertex %0d.  s15=%0d s30=%0d", K, s15, s30);

        neg_bad=0;
        for (c=0;c<8;c=c+1) begin
            lhs = cd(q15,c) <<< 0; rhs = -(cd(q0,c) <<< s15);   // C^15 value == -q0 value
            if (lhs !== rhs) neg_bad=neg_bad+1;
        end
        id_bad=0;
        for (c=0;c<8;c=c+1) begin
            lhs = cd(q30,c) <<< 0; rhs = cd(q0,c) <<< s30;      // C^30 value == +q0 value
            if (lhs !== rhs) id_bad=id_bad+1;
        end
        $display("  C^15 == -q0 (the fold): coord mismatches = %0d", neg_bad);
        $display("  C^30 == +q0 (identity): coord mismatches = %0d", id_bad);
        $display("VERDICT: %s -- arithmetic tick signed: C^15 = -I (fold), C^30 = +I, exact on the normalized golden datum.",
                 (neg_bad==0 && id_bad==0)?"PASS":"FAIL");
        $finish;
    end
endmodule
