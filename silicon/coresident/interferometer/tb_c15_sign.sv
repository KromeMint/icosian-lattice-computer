`timescale 1ns/1ps
// Sign C^15 = -I on the ARITHMETIC tick golden_tick (g5 q g6, normalized) over ALL 120 carrier vertices,
// at the parameterized word width W. No board; verilator is bit-identical to silicon for exact logic.
// For each vertex q0: clock the tick iterator, check value C^15(q0) = -q0 (fold) and C^30(q0) = +q0.
// Value compare is per golden coord (coord/2^s; 1 and phi Q-independent -> compare coefficient-wise),
// cross-multiplied by the scale. Confirms the normalized path is exact at W (closes the "W=16 hole").
module tb_c15_sign #(parameter int W=32);
    logic clk=0; always #5 clk=~clk;
    logic load; logic signed [8*W-1:0] q_in; logic signed [W-1:0] s_in;
    logic signed [8*W-1:0] q; logic signed [W-1:0] s;
    tick_iter #(.W(W)) u (.clk, .load, .q_in, .s_in, .q, .s);

    logic signed [15:0] mem [0:1079];
    logic signed [8*W-1:0] q0, q15, q30; logic signed [W-1:0] s15, s30;
    integer K, c, n, neg_bad, id_bad, sneg; longint lhs, rhs;
    function automatic longint cd(input logic signed [8*W-1:0] v, input int c); cd = $signed(v[c*W +: W]); endfunction

    initial begin
        $readmemh("machine_init.hex", mem);
        neg_bad=0; id_bad=0; sneg=0;
        for (K=0;K<120;K=K+1) begin
            for (c=0;c<8;c=c+1) q0[c*W +: W] = $signed(mem[K*9 + c]);
            @(negedge clk); q_in=q0; s_in='0; load=1;
            @(negedge clk); load=0;
            for (n=1;n<=15;n=n+1) @(negedge clk);
            q15=q; s15=s;
            for (n=16;n<=30;n=n+1) @(negedge clk);
            q30=q; s30=s;
            if (s15<0 || s30<0) sneg=sneg+1;                 // informational: integer Q8 vertices scale negative
            // value(q,s) = coord/2^s. Compare to q0 (s=0) at common denom M=max(s,0); shifts stay >=0
            // (s may be negative for the 8 integer Q8 vertices -- that is fine, not an error).
            for (c=0;c<8;c=c+1) begin
                begin integer M; M = (s15>0)?s15:0;                     // C^15 value == -q0 value
                    lhs = cd(q15,c) <<< (M-s15);  rhs = -(cd(q0,c) <<< M);
                    if (lhs !== rhs) neg_bad=neg_bad+1; end
                begin integer M; M = (s30>0)?s30:0;                     // C^30 value == +q0 value
                    lhs = cd(q30,c) <<< (M-s30);  rhs =  (cd(q0,c) <<< M);
                    if (lhs !== rhs) id_bad=id_bad+1; end
            end
        end
        $display("C^15 signing on golden_tick, W=%0d, ALL 120 vertices:", W);
        $display("  C^15 == -q0 (fold): coord mismatches = %0d / %0d", neg_bad, 120*8);
        $display("  C^30 == +q0 (identity): coord mismatches = %0d / %0d", id_bad, 120*8);
        $display("  (info) vertices with negative normalized scale = %0d (the integer Q8 quaternions -- handled)", sneg);
        $display("VERDICT: %s -- arithmetic tick C^15=-I / C^30=+I exact on all 120 vertices at W=%0d.",
                 (neg_bad==0 && id_bad==0)?"PASS":"FAIL", W);
        $finish;
    end
endmodule
