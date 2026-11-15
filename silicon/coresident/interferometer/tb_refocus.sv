// tb_refocus -- COUNTER-PROPAGATING perturbations, and the time at which they
// re-meet. Four arms: clean-forward, probe-forward, clean-backward,
// probe-backward. Each probe is differenced against its OWN clean reference,
// so what is tracked is two perturbed SLOT INDICES, one sweeping forward under
// sigma and one sweeping backward under sigma^-1.
//
// WHY FOUR ARMS AND NOT TWO: two perturbations on the SAME arm can never
// re-meet -- a permutation preserves distinctness, so two wrong slots stay two
// wrong slots forever. And differencing forward-arm against backward-arm
// directly is dominated by the two base states, which disagree almost
// everywhere. The only object that can coincide is the pair of slot indices.
//
// PREDICTION, recorded in prose before the run:
//   fwd slot at step u = sigma^u(a); bwd slot = sigma^-u(b). They coincide
//   when sigma^(2u)(a) = b. Each loop is a 30-cycle, so with d = b's offset
//   from a along the loop:
//     * different loops        -> NEVER coincide
//     * same loop, d ODD       -> NEVER coincide (2u only reaches even
//                                 residues mod 30)
//     * same loop, d EVEN      -> coincide at EXACTLY TWO u in 0..29:
//                                 d/2 and d/2 + 15 (the antipodal partner)
//   So the answer is a TIME, not a value, and "unreachable" is a silence.
//
// The residual is computed in the testbench. A TB is not a tap; no wide state
// leaves any module. The hardware detector this stands in for is a 7-bit
// equality comparator on the two slot indices.
//
//   +a=N +b=N   the two injection nodes
//
// HAILO 040208Z NOV 26
`timescale 1ns/1ps
module tb_refocus;
    localparam int NB = 7;
    localparam int N  = 120;

    logic clk = 0, rst = 1, load = 0, enable = 0;
    logic [N*NB-1:0] seed;
    logic inj_en = 0;
    logic [6:0] a_node = 7'd37, b_node = 7'd8;
    logic [NB-1:0] bad = 7'd127;          // outside the 0..119 label range

    logic [N*NB-1:0] cf, pf, cb, pb;

    perm_inject_arm     #(.NB(NB)) u_cf (
        .clk(clk), .rst(rst), .load(load), .enable(enable), .seed(seed),
        .inj_en(1'b0), .inj_node(7'd0), .inj_val('0), .state(cf));
    perm_inject_arm     #(.NB(NB)) u_pf (
        .clk(clk), .rst(rst), .load(load), .enable(enable), .seed(seed),
        .inj_en(inj_en), .inj_node(a_node), .inj_val(bad), .state(pf));
    perm_inject_arm_inv #(.NB(NB)) u_cb (
        .clk(clk), .rst(rst), .load(load), .enable(enable), .seed(seed),
        .inj_en(1'b0), .inj_node(7'd0), .inj_val('0), .state(cb));
    perm_inject_arm_inv #(.NB(NB)) u_pb (
        .clk(clk), .rst(rst), .load(load), .enable(enable), .seed(seed),
        .inj_en(inj_en), .inj_node(b_node), .inj_val(bad), .state(pb));

    always #5 clk = ~clk;

    int nf, nb_, sf, sb;
    task automatic slots();
        nf = 0; nb_ = 0; sf = -1; sb = -1;
        for (int k = 0; k < N; k++) begin
            if (cf[k*NB +: NB] !== pf[k*NB +: NB]) begin
                nf++; if (sf < 0) sf = k;
            end
            if (cb[k*NB +: NB] !== pb[k*NB +: NB]) begin
                nb_++; if (sb < 0) sb = k;
            end
        end
    endtask

    int av = 37, bv = 8, ncoin = 0;

    initial begin
        void'($value$plusargs("a=%d", av));
        void'($value$plusargs("b=%d", bv));
        a_node = 7'(av); b_node = 7'(bv);
        for (int k = 0; k < N; k++) seed[k*NB +: NB] = NB'(k);

        repeat (2) @(posedge clk);
        rst = 0;
        @(posedge clk);
        load = 1; @(posedge clk); load = 0;

        slots();
        $display("a=%0d b=%0d", av, bv);
        $display("  before any tick: fwd_n %0d bwd_n %0d", nf, nb_);

        enable = 1; inj_en = 1;
        @(posedge clk);
        inj_en = 0;
        slots();
        $display("%4s %8s %8s %8s %8s %10s", "u", "fwd_n", "fwd_slot",
                 "bwd_n", "bwd_slot", "coincide");
        $display("%4d %8d %8d %8d %8d %10d", 0, nf, sf, nb_, sb, (sf == sb));
        if (sf == sb) ncoin++;

        for (int u = 1; u <= 34; u++) begin
            @(posedge clk);
            slots();
            $display("%4d %8d %8d %8d %8d %10d", u, nf, sf, nb_, sb, (sf == sb));
            if (sf == sb) ncoin++;
        end
        enable = 0;
        $display("  coincidences in u = 0..34: %0d", ncoin);
        $finish;
    end
endmodule
