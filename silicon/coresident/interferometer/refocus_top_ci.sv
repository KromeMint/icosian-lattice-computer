// refocus_top -- the successor item: a SINGLE top holding the forward and
// backward arms AND the detector, with ONE narrow verdict out.
//
// Everything before this was measured with the residual computed in a
// TESTBENCH, and detect_ref4/detect_sent2 were synthesised STANDALONE with
// the states as PORTS -- so their 757/399 LUT excluded every flip-flop they
// read. This is the first time the detector is wired to the arms.
//
// NO CLEAN REFERENCE ARMS. The injected value is a SENTINEL outside the
// 0..119 label range, so "where is the perturbation" is "which slot holds the
// sentinel" -- a compare against a constant. That saving was priced last bell
// (757 -> 399 LUT, 1.90x) and is BUILT here for the first time.
//
// THE ANSWER IS A TIME, so the verdict is a time:
//   [31]    coincided
//   [30:25] first_u    -- tick index of the first coincidence
//   [24:19] second_u   -- the fold partner, expected first_u + 15
//   [18:12] u_now      -- ticks elapsed
//   [11:0]  reserved
// Nothing else leaves. No slot index: extracting one needs a priority encoder
// over 120 flags, and the answer does not require it.
//
// HAILO 040430Z NOV 26
module refocus_top_ci #(
    parameter int NB = 7,
    parameter int N  = 120,
    parameter logic [NB-1:0] SENT = 7'd127
) (
    input  logic            clk,
    input  logic            rst,
    input  logic            load,
    input  logic            enable,
    input  logic [N*NB-1:0] seed,
    input  logic            inj_en,
    input  logic [6:0]      a_node,
    input  logic [6:0]      b_node,
    output logic [31:0]     verdict
);
    logic [N*NB-1:0] pf, pb;

    perm_inject_arm_ci #(.NB(NB)) u_fwd (
        .clk(clk), .rst(rst), .load(load), .enable(enable), .seed(seed),
        .inj_en(inj_en), .inj_node(a_node), .inj_val(SENT), .state(pf));

    perm_inject_arm_inv_ci #(.NB(NB)) u_bwd (
        .clk(clk), .rst(rst), .load(load), .enable(enable), .seed(seed),
        .inj_en(inj_en), .inj_node(b_node), .inj_val(SENT), .state(pb));

    logic coincide;
    detect_sent2 #(.NB(NB), .N(N), .SENT(SENT)) u_det (
        .pf(pf), .pb(pb), .coincide(coincide));

    logic        hit;
    logic [5:0]  first_u, second_u;
    logic [6:0]  u_now;
    logic        seen2;

    assign verdict = {hit, first_u, second_u, u_now, 12'b0};

    always_ff @(posedge clk) begin
        if (rst) begin
            hit <= 1'b0; first_u <= '0; second_u <= '0;
            u_now <= '0; seen2 <= 1'b0;
        end else if (load) begin
            hit <= 1'b0; first_u <= '0; second_u <= '0;
            u_now <= '0; seen2 <= 1'b0;
        end else if (enable) begin
            // ⛔ u_now must index THE STATE CURRENTLY VISIBLE, not the next one.
            // First version incremented on the injection cycle too, so every
            // reported index came out +1 against the testbench measurement
            // (2/17 where the TB gave 1/16). The fold gap stayed exactly 15,
            // which is what proved it was a LABELLING offset and not a broken
            // law -- an invariant that survives localises the error to the
            // thing that did not. A reader computing d = 2*first_u would have
            // got 4 for an offset of 2.
            if (inj_en)
                u_now <= '0;              // the injection cycle DEFINES u = 0
            else begin
                if (coincide) begin
                    if (!hit) begin
                        hit     <= 1'b1;
                        first_u <= u_now[5:0];
                    end else if (!seen2) begin
                        seen2    <= 1'b1;
                        second_u <= u_now[5:0];
                    end
                end
                u_now <= u_now + 7'd1;
            end
        end
    end
endmodule
