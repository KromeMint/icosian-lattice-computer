// One interferometer unit: forward arm (C) + inverse arm (C^-1) from the same seed.
// The arms coincide every 15 ticks (the group period), constructively at the fold. The self-cert
// checks all-120 coincidence at EVERY real coincidence (a period-15 phase counter `cc`, so it stays
// aligned forever -- fixing the arbitrary-width wrap that aliased on silicon). FMOD is a
// FRAMEWORK-tied observability modulus (30 = tick order; sweep to 180 for the deeper weld).
//
// Scalar readout: exposes both arms' node LABELS at one representative per tick-loop {0,2,4,18}
// (0 is Q8/integer, 2&4 are pure-phi, 18 is Q8) so the scalar fringe <fwd|inv> can be scored
// off-chip against the codebook -- the scalar seam, measured on fabric.
module interferometer_unit #(parameter int NB = 7, parameter int FMOD = 30) (
    input  logic clk, input logic rst, input logic load, input logic enable,
    input  logic [120*NB-1:0] fwd_seed,
    input  logic [120*NB-1:0] inv_seed,
    output logic ro_match,                 // live Q8-seam coincidence (fringe observable)
    output logic all_match,                // live all-120 coincidence
    output logic [7:0] tick_cnt,           // phase mod FMOD (observability / alignment)
    output logic [4*NB-1:0] obs_fwd,       // fwd labels at loop reps {0,2,4,18}
    output logic [4*NB-1:0] obs_inv,       // inv labels at loop reps {0,2,4,18}
    output logic sticky_err                // latched self-cert (0 = clean)
);
    logic [120*NB-1:0] fs, is_;
    prime_group_tick #(.NODE_BITS(NB)) u_fwd (.clk(clk), .rst(rst), .load(load), .enable(enable),
                                              .state_in(fwd_seed), .state_out(fs));
    carrier_tick_inv  #(.NODE_BITS(NB)) u_inv (.clk(clk), .rst(rst), .load(load), .enable(enable),
                                              .state_in(inv_seed), .state_out(is_));
    // cc = coincidence phase (period 15, group-derived); tick_cnt = observability phase (mod FMOD)
    logic [3:0] cc; logic run;
    always_ff @(posedge clk) begin
        if (rst)              begin cc <= 4'd0; tick_cnt <= 8'd0; run <= 1'b0; end
        else if (load)        begin cc <= 4'd0; tick_cnt <= 8'd0; run <= 1'b1; end
        else if (enable&&run) begin
            cc       <= (cc==4'd14)       ? 4'd0 : cc + 4'd1;
            tick_cnt <= (tick_cnt==FMOD-1)? 8'd0 : tick_cnt + 8'd1;
        end
    end
    wire check = enable & run & (cc==4'd0);   // every real coincidence (t = 0,15,30,...), aligned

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
    assign obs_fwd = {fs[18*NB +: NB], fs[4*NB +: NB], fs[2*NB +: NB], fs[0*NB +: NB]};
    assign obs_inv = {is_[18*NB +: NB], is_[4*NB +: NB], is_[2*NB +: NB], is_[0*NB +: NB]};

    always_ff @(posedge clk) begin
        if (rst)                     sticky_err <= 1'b0;
        else if (check & ~all_match) sticky_err <= 1'b1;   // OR-latch, aligned to real coincidences
    end
endmodule
