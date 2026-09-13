// 72-plate interferometer article = NU units, each = 1 forward plate (C) + 1 inverse plate (C^-1)
// sharing a Q8-seam fringe read-out and a self-cert. Default NU=36 -> 36 forward + 36 inverse = 72
// plates. Minimal I/O (internal seeds + internal load pulse) for a clean out-of-context synth, in the
// style of scaled_perm_coupled_top. Global sticky = OR of every unit's self-cert; fringe_ok = AND of
// every unit's Q8 coincidence at the fold.
module interferometer_top #(parameter int NU = 36, parameter int NB = 7) (
    input  logic clk,
    input  logic rst,
    input  logic enable,
    output logic global_sticky,   // 1 if ANY unit's self-cert latched a fault
    output logic fringe_ok        // 1 when all units' Q8 seam is coincident (registered)
);
    // one-shot load pulse after reset: load the seeds on the first post-reset cycle
    logic loaded;
    always_ff @(posedge clk) loaded <= rst ? 1'b0 : 1'b1;
    wire load = ~loaded & ~rst;

    logic [NU-1:0] stk, rom;
    genvar u, n;
    generate
        for (u = 0; u < NU; u = u + 1) begin : units
            logic [120*NB-1:0] sd;
            for (n = 0; n < 120; n = n + 1) begin : seedgen
                assign sd[n*NB +: NB] = (n + u) % 120;    // distinct per-unit seed (valid labels)
            end
            logic ro, am; logic [7:0] tc; logic sk;
            interferometer_unit #(.NB(NB)) U (
                .clk(clk), .rst(rst), .load(load), .enable(enable),
                .fwd_seed(sd), .inv_seed(sd),
                .ro_match(ro), .all_match(am), .tick_cnt(tc), .sticky_err(sk));
            assign stk[u] = sk;
            // register each unit's fold-time Q8 coincidence for a stable global fringe flag
            logic rq;
            always_ff @(posedge clk)
                rq <= rst ? 1'b0 : ((tc==8'd15) ? ro : rq);
            assign rom[u] = rq;
        end
    endgenerate
    always_ff @(posedge clk) begin
        global_sticky <= rst ? 1'b0 : (|stk);
        fringe_ok     <= rst ? 1'b0 : (&rom);
    end
endmodule
