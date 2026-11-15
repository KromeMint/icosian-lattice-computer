// Does refocus_top reproduce the law the TB-side measurement found?
// a=37 b=8 (d=2 even) -> first_u 1, second_u 16.  +a/+b selectable.
`timescale 1ns/1ps
module tb_refocus_top_ci;
    localparam int NB=7, N=120;
    logic clk=0, rst=1, load=0, enable=0, inj_en=0;
    logic [N*NB-1:0] seed;
    logic [6:0] a=7'd37, b=7'd8;
    logic [31:0] v;
    int av=37, bv=8;
    refocus_top_ci #(.NB(NB),.N(N)) dut (.clk,.rst,.load,.enable,.seed,
        .inj_en,.a_node(a),.b_node(b),.verdict(v));
    always #5 clk=~clk;
    initial begin
        void'($value$plusargs("a=%d",av)); void'($value$plusargs("b=%d",bv));
        a=7'(av); b=7'(bv);
        for (int k=0;k<N;k++) seed[k*NB +: NB]=NB'(k);
        repeat (2) @(posedge clk); rst=0;
        @(posedge clk); load=1; @(posedge clk); load=0;
        enable=1; inj_en=1; @(posedge clk); inj_en=0;
        repeat (34) @(posedge clk);
        enable=0; #1;
        $display("a=%0d b=%0d  verdict %08h  coincided %0d  first_u %0d  second_u %0d  u_now %0d",
                 av, bv, v, v[31], v[30:25], v[24:19], v[18:12]);
        $finish;
    end
endmodule
