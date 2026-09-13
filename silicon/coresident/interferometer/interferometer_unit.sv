// One interferometer unit: a forward arm (C) and an inverse arm (C^-1) from the same seed.
// At the fold (15 ticks) both arms hold C^15(seed) and therefore COINCIDE on every node
// (constructive interference). The comparator samples the readout nodes when `check` is strobed
// and OR-latches any forward/inverse mismatch into a sticky error bit = the on-chip self-cert.
//
// Readout = Q8 sigma-fixed seam {0,45,58,59,60,61,74,119} (the fringe / coherence subspace)
//           + one tap per private tick-loop {2,4} -> full 120-node fault coverage (10 nodes).
module interferometer_unit #(parameter int NB = 7) (
    input  logic clk, input logic rst, input logic load, input logic enable,
    input  logic [120*NB-1:0] fwd_seed,
    input  logic [120*NB-1:0] inv_seed,
    output logic ro_match,                        // combinational: arms coincide on readout NOW
    output logic all_match,                       // combinational: arms coincide on ALL 120 NOW
    output logic [7:0] tick_cnt,                  // ticks since load (observability / self-timed)
    output logic sticky_err                       // latched: a mismatch at a coincidence checkpoint
);
    // self-timed controller: count ticks since load; the arms coincide every 15 ticks (fold t=15,
    // return t=30). Strobe the self-cert comparator at those checkpoints internally.
    logic run;
    always_ff @(posedge clk) begin
        if (rst)              begin tick_cnt <= 8'd0; run <= 1'b0; end
        else if (load)        begin tick_cnt <= 8'd0; run <= 1'b1; end
        else if (enable&&run) tick_cnt <= tick_cnt + 8'd1;
    end
    wire check = enable & run & ((tick_cnt==8'd15) | (tick_cnt==8'd30));  // coincidence checkpoints
    logic [120*NB-1:0] fs, is_;
    prime_group_tick #(.NODE_BITS(NB)) u_fwd (.clk(clk), .rst(rst), .load(load), .enable(enable),
                                              .state_in(fwd_seed), .state_out(fs));
    carrier_tick_inv  #(.NODE_BITS(NB)) u_inv (.clk(clk), .rst(rst), .load(load), .enable(enable),
                                              .state_in(inv_seed), .state_out(is_));
    // ro_match = arms coincide on the Q8 sigma-fixed seam {0,45,58,59,60,61,74,119} (fringe
    // observable) plus one tap per private tick-loop {2,4}. Explicit compares (iverilog-friendly).
    function automatic logic eqn(input int nd);
        eqn = (fs[nd*NB +: NB] == is_[nd*NB +: NB]);
    endfunction
    always_comb begin
        ro_match = eqn(0) & eqn(45) & eqn(58) & eqn(59) & eqn(60) & eqn(61) & eqn(74) & eqn(119)
                 & eqn(2) & eqn(4);
        all_match = 1'b1;
        for (int n=0; n<120; n++)
            if (fs[n*NB +: NB] != is_[n*NB +: NB]) all_match = 1'b0;
    end
    // Self-cert: at a coincidence point (fold t=15, return t=30) the two arms MUST agree on all 120
    // nodes. OR-latch any disagreement into one sticky bit = full-coverage on-chip self-cert.
    // (ro_match on the Q8 seam is the interferometer FRINGE observable, exposed separately.)
    always_ff @(posedge clk) begin
        if (rst)                     sticky_err <= 1'b0;
        else if (check & ~all_match) sticky_err <= 1'b1;   // OR-latch: once set, stays set
    end
endmodule
