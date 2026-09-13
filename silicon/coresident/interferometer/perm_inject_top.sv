// Injectable perm engine vs BASE perm values (the manipulation instrument).
// BASE arm runs the carrier tick undisturbed (golden). INJECT arm runs the same tick but can have a
// value forced onto any node at runtime. A per-node comparator reports where they differ: the diff
// mask (which nodes), the count, and a sticky "diverged" latch. No injection -> 0 diff (self-cert);
// an injection -> the comparator localizes and traces the fault's propagation (the seam).
module perm_inject_top #(parameter int NB = 7) (
    input  logic clk, rst, enable,
    input  logic inj_en,
    input  logic [6:0] inj_node,
    input  logic [NB-1:0] inj_val,
    output logic [119:0] diff_mask,   // 1 where inject != base
    output logic [7:0]   diff_count,  // popcount of diff_mask
    output logic         sticky_diff  // latched: any divergence seen since reset
);
    logic loaded;
    always_ff @(posedge clk) loaded <= rst ? 1'b0 : 1'b1;
    wire load = ~loaded & ~rst;

    logic [120*NB-1:0] base_seed, base_state, inj_state;
    genvar n;
    generate for (n=0;n<120;n=n+1) assign base_seed[n*NB +: NB] = n[NB-1:0]; endgenerate

    perm_inject_arm #(.NB(NB)) u_base (
        .clk(clk), .rst(rst), .load(load), .enable(enable),
        .seed(base_seed), .inj_en(1'b0), .inj_node(7'd0), .inj_val('0), .state(base_state));
    perm_inject_arm #(.NB(NB)) u_inj (
        .clk(clk), .rst(rst), .load(load), .enable(enable),
        .seed(base_seed), .inj_en(inj_en), .inj_node(inj_node), .inj_val(inj_val), .state(inj_state));

    always_comb begin
        for (int m=0;m<120;m++)
            diff_mask[m] = (base_state[m*NB +: NB] != inj_state[m*NB +: NB]);
    end
    always_comb begin
        diff_count = 8'd0;
        for (int m=0;m<120;m++) diff_count = diff_count + {7'd0, diff_mask[m]};
    end
    always_ff @(posedge clk) sticky_diff <= rst ? 1'b0 : (sticky_diff | (|diff_mask));
endmodule
