// 72-plate interferometer article = NU units, each = 1 forward plate (C) + 1 inverse plate (C^-1)
// sharing a Q8-seam fringe read-out and a self-cert. Default NU=36 -> 72 plates. FMOD is the
// framework-tied observability modulus (30 = tick order; sweep to 180 for the deeper weld).
// Minimal I/O (internal seeds + load pulse) for a clean OOC synth.
module interferometer_top #(parameter int NU = 36, parameter int NB = 7, parameter int FMOD = 30) (
    input  logic clk,
    input  logic rst,
    input  logic enable,
    output logic global_sticky,       // 1 if ANY unit's self-cert latched a fault
    output logic fringe_ok,           // 1 when all units' Q8 seam coincident at a checkpoint
    output logic [7:0] obs_tick,      // unit-0 phase (mod FMOD)
    output logic obs_ro,              // unit-0 live Q8 coincidence (fringe)
    output logic [4*NB-1:0] obs_fwd,  // unit-0 forward labels at loop reps {0,2,4,18}
    output logic [4*NB-1:0] obs_inv   // unit-0 inverse labels at loop reps {0,2,4,18}
);
    logic loaded;
    always_ff @(posedge clk) loaded <= rst ? 1'b0 : 1'b1;
    wire load = ~loaded & ~rst;

    logic [NU-1:0] stk, rom;
    genvar u, n;
    generate
        for (u = 0; u < NU; u = u + 1) begin : units
            logic [120*NB-1:0] sd;
            for (n = 0; n < 120; n = n + 1) begin : seedgen
                assign sd[n*NB +: NB] = (n + u) % 120;
            end
            logic ro, am; logic [7:0] tc; logic sk;
            logic [4*NB-1:0] of_, oi_;
            interferometer_unit #(.NB(NB), .FMOD(FMOD)) U (
                .clk(clk), .rst(rst), .load(load), .enable(enable),
                .fwd_seed(sd), .inv_seed(sd),
                .ro_match(ro), .all_match(am), .tick_cnt(tc),
                .obs_fwd(of_), .obs_inv(oi_), .sticky_err(sk));
            assign stk[u] = sk;
            logic rq;
            always_ff @(posedge clk)
                rq <= rst ? 1'b0 : ((tc==8'd15) ? ro : rq);
            assign rom[u] = rq;
            if (u == 0) begin : obs
                assign obs_tick = tc;
                assign obs_ro   = ro;
                assign obs_fwd  = of_;
                assign obs_inv  = oi_;
            end
        end
    endgenerate
    always_ff @(posedge clk) begin
        global_sticky <= rst ? 1'b0 : (|stk);
        fringe_ok     <= rst ? 1'b0 : (&rom);
    end
endmodule
