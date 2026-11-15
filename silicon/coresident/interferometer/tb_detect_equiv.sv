// tb_detect_equiv -- do the two detectors AGREE? A cheaper detector that
// gives different answers is not a saving. Both run on the SAME four arms,
// every tick, and disagreement is counted (not asserted away).
`timescale 1ns/1ps
module tb_detect_equiv;
    localparam int NB = 7, N = 120;
    logic clk = 0, rst = 1, load = 0, enable = 0;
    logic [N*NB-1:0] seed;
    logic inj_en = 0;
    logic [6:0] a_node = 7'd37, b_node = 7'd8;
    logic [N*NB-1:0] cf, pf, cb, pb;
    int av = 37, bv = 8, dis = 0, n4 = 0, n2 = 0;

    perm_inject_arm     #(.NB(NB)) u_cf (.clk,.rst,.load,.enable,.seed,
        .inj_en(1'b0),.inj_node(7'd0),.inj_val('0),.state(cf));
    perm_inject_arm     #(.NB(NB)) u_pf (.clk,.rst,.load,.enable,.seed,
        .inj_en,.inj_node(a_node),.inj_val(7'd127),.state(pf));
    perm_inject_arm_inv #(.NB(NB)) u_cb (.clk,.rst,.load,.enable,.seed,
        .inj_en(1'b0),.inj_node(7'd0),.inj_val('0),.state(cb));
    perm_inject_arm_inv #(.NB(NB)) u_pb (.clk,.rst,.load,.enable,.seed,
        .inj_en,.inj_node(b_node),.inj_val(7'd127),.state(pb));

    logic c4, c2;
    detect_ref4  #(.NB(NB),.N(N)) d4 (.cf,.pf,.cb,.pb,.coincide(c4));
    detect_sent2 #(.NB(NB),.N(N)) d2 (.pf,.pb,.coincide(c2));

    always #5 clk = ~clk;
    initial begin
        void'($value$plusargs("a=%d", av));
        void'($value$plusargs("b=%d", bv));
        a_node = 7'(av); b_node = 7'(bv);
        for (int k = 0; k < N; k++) seed[k*NB +: NB] = NB'(k);
        repeat (2) @(posedge clk); rst = 0;
        @(posedge clk); load = 1; @(posedge clk); load = 0;
        enable = 1; inj_en = 1; @(posedge clk); inj_en = 0;
        for (int u = 0; u <= 34; u++) begin
            if (u > 0) @(posedge clk);
            #1;
            if (c4 !== c2) dis++;
            if (c4) n4++;
            if (c2) n2++;
        end
        enable = 0;
        $display("a=%0d b=%0d  ref4_fires %0d  sent2_fires %0d  disagreements %0d",
                 av, bv, n4, n2, dis);
        $finish;
    end
endmodule
