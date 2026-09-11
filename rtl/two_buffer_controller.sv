// The two-buffer value+validity controller: one lineage step of the bridge operator
//   h_r^(j) = M_(j+1) . (E - r*I) . M_j
// on the carrier's scalar golden field. ASSEMBLES existing verified modules; authors no
// arithmetic, no permutation, no seam, no fold:
//   buffer A (current)  = field_in            (String placed reverse-tick on a 30-loop)
//   buffer B (routed)   = E(field_in)          via prime_group_tick (the carrier shift E)
//   child               = B - r*A              via golden_mul (by r) + golden_add (negated)
//   validity mask M     = node_v = A.valid & B.valid   -- this signal rejects the closing edge
//   closure             = node_v & (child == 0 in Z[phi])
//
// r is a COMPILE-TIME parameter (r=phi=(0,1)): golden_mul by the constant folds to adds
// (phi*(a,b)=(b,a+b)), 0 DSP. The closure popcount is PIPELINED off the routed register so
// the readout aggregation is not on the shift+relate path.
module two_buffer_controller #(
    parameter int W = 32,
    parameter signed [W-1:0] R_A = 0,   // tuning r as a golden pair; r=phi is (0,1)
    parameter signed [W-1:0] R_B = 1
) (
    input  logic                    clk,
    input  logic                    rst,
    input  logic                    start,
    input  logic [120*(2*W+1)-1:0]  field_in,  // 120 x {valid, a[W], b[W]} (valid at MSB)
    output logic                    done,
    output logic [7:0]              closures,
    output logic [119:0]            node_closed,
    output logic                    ovf
);
    localparam int PW = 2*W + 1;

    // ---- buffer B: route the whole {valid,a,b} field through the carrier permutation ----
    logic              perm_load, perm_en;
    logic [120*PW-1:0] routed;
    prime_group_tick #(.NODE_BITS(PW)) u_shift (
        .clk(clk), .rst(rst), .load(perm_load), .enable(perm_en),
        .state_in(field_in), .state_out(routed));

    // ---- per-node relationship child = routed - r*current  (r constant -> adds, 0 DSP) ----
    logic [119:0] closed_c, ovf_c;
    genvar n;
    generate
        for (n = 0; n < 120; n = n + 1) begin : ND
            wire                cv = field_in[n*PW + 2*W];
            wire signed [W-1:0] ca = field_in[n*PW + W +: W];
            wire signed [W-1:0] cb = field_in[n*PW     +: W];
            wire                rv = routed  [n*PW + 2*W];
            wire signed [W-1:0] ra = routed  [n*PW + W +: W];
            wire signed [W-1:0] rb = routed  [n*PW     +: W];
            wire signed [W-1:0] pa, pb; wire movf;
            golden_mul #(.W(W)) u_mul (.a(ca), .b(cb), .c(R_A), .d(R_B),
                                       .ya(pa), .yb(pb), .ovf(movf));   // const r -> folds
            wire signed [W-1:0] cha, chb; wire aovf;
            golden_add #(.W(W)) u_add (.a(ra), .b(rb), .c(-pa), .d(-pb),
                                       .ya(cha), .yb(chb), .ovf(aovf));
            wire node_v = cv & rv;                       // validity mask (closing edge)
            assign closed_c[n] = node_v & (cha == '0) & (chb == '0);
            assign ovf_c[n]    = node_v & (movf | aovf);
        end
    endgenerate

    // ---- pipeline: stage 1 registers per-node closed/ovf; stage 2 popcounts them ----
    logic [119:0] closed_r;
    logic         ovf_r;
    logic [7:0]   cnt;
    integer i;
    always_comb begin
        cnt = 8'd0;
        for (i = 0; i < 120; i = i + 1) cnt = cnt + closed_r[i];
    end

    typedef enum logic [2:0] {S_IDLE, S_LOAD, S_TICK, S_RELATE, S_COUNT, S_DONE} st_t;
    st_t st;
    always_ff @(posedge clk) begin
        if (rst) begin
            st <= S_IDLE; perm_load <= 1'b0; perm_en <= 1'b0;
            done <= 1'b0; closures <= 8'd0; ovf <= 1'b0;
            closed_r <= '0; ovf_r <= 1'b0; node_closed <= '0;
        end else begin
            perm_load <= 1'b0; perm_en <= 1'b0;
            case (st)
                S_IDLE:   if (start) begin perm_load <= 1'b1; done <= 1'b0; st <= S_LOAD; end
                S_LOAD:   begin perm_en <= 1'b1; st <= S_TICK; end     // one forward tick -> routed
                S_TICK:   st <= S_RELATE;                              // routed now stable
                S_RELATE: begin closed_r <= closed_c; ovf_r <= |ovf_c; // stage 1: register per-node
                                node_closed <= closed_c; st <= S_COUNT; end
                S_COUNT:  begin closures <= cnt; ovf <= ovf_r;         // stage 2: popcount registered
                                done <= 1'b1; st <= S_DONE; end
                S_DONE:   st <= S_IDLE;
            endcase
        end
    end
endmodule
