// An injectable permutation arm: ticks by C every cycle (combinational C-permute, then register),
// and can INJECT a value onto any node in the SAME cycle (override the next-state node) -- so an
// injection does NOT skip a tick, keeping base and inject arms tick-aligned (the load-override
// version desynced them). No injection => identical to a plain tick.
module perm_inject_arm_inv_ci #(parameter int NB = 7) (
    input  logic clk, rst,
    input  logic load,                     // one-shot seed load
    input  logic enable,                   // free-run tick
    input  logic [120*NB-1:0] seed,
    input  logic inj_en,                   // inject this cycle (tick still happens)
    input  logic [6:0] inj_node,
    input  logic [NB-1:0] inj_val,
    output logic [120*NB-1:0] state
);
    logic [120*NB-1:0] nxt, ov;
    carrier_perm_comb_inv #(.NB(NB)) u_tick (.state_in(state), .nxt(nxt));
    always_comb begin
        ov = nxt;
        // ⛔ CONSTANT-INDEX form. The original writes
        //   ov[inj_node*NB +: NB] = inj_val
        // which is a VARIABLE-index write into an 840-bit vector. Measured in
        // refocus_top: the two arms' injection muxes are ~2,456 LUT6 of a
        // 2,862 total -- SIX TIMES the detector they feed. Same defect that
        // cost 13,574 LUT on the packet arm (golden_machine_const's for-loop
        // vs my direct index), now found on the LABEL arm.
        if (inj_en)
            for (int k = 0; k < 120; k++)
                if (inj_node == 7'(k)) ov[k*NB +: NB] = inj_val;
    end
    always_ff @(posedge clk) begin
        if (rst)          state <= '0;
        else if (load)    state <= seed;
        else if (enable)  state <= ov;
    end
endmodule
