`timescale 1ns/1ps
// Silicon harness for the two-buffer value+validity controller.
//  PS supplies the fabric clock; the 30-term r=phi String is baked (two_buffer_phi.hex),
//  packed into the controller's field_in. An FSM pulses start, and an ILA captures the
//  result: closures (must read 29 on the fabric), ovf, done, and the per-node closed mask.
//  No VIO, no PS software -- same pattern as scan15_top_simd.
module two_buffer_top;
    localparam int W  = 32;
    localparam int PW = 2*W + 1;

    wire clk, resetn;
    bd_wrapper u_ps (.pl_clk0(clk), .pl_resetn0(resetn));
    wire rst = ~resetn;

    // baked String field: 360 words = 120 nodes x {a, b, valid}
    logic [W-1:0] vec [0:359];
    initial $readmemh("two_buffer_phi.hex", vec);

    logic [120*PW-1:0] field_in;
    genvar n;
    generate
        for (n = 0; n < 120; n = n + 1) begin : PACK
            assign field_in[n*PW     +: W] = vec[n*3 + 1];    // b
            assign field_in[n*PW + W +: W] = vec[n*3 + 0];    // a
            assign field_in[n*PW + 2*W]    = vec[n*3 + 2][0]; // valid
        end
    endgenerate

    logic         start;
    logic         done;
    logic [7:0]   closures;
    logic [119:0] node_closed;
    logic         ovf;

    // r = phi = (0,1) is the controller's default parameter (R_A=0, R_B=1)
    two_buffer_controller #(.W(W)) u_ctrl (
        .clk(clk), .rst(rst), .start(start),
        .field_in(field_in),
        .done(done), .closures(closures), .node_closed(node_closed), .ovf(ovf));

    typedef enum logic [1:0] {S_WAIT, S_GO, S_RUN, S_HOLD} st_t;
    st_t st;
    logic [7:0] wct;
    always_ff @(posedge clk) begin
        if (rst) begin st <= S_WAIT; start <= 1'b0; wct <= 8'd0; end
        else begin
            start <= 1'b0;
            case (st)
                S_WAIT: begin wct <= wct + 8'd1; if (wct == 8'd20) st <= S_GO; end
                S_GO:   begin start <= 1'b1; st <= S_RUN; end
                S_RUN:  if (done) st <= S_HOLD;
                S_HOLD: st <= S_HOLD;                 // steady: ILA reads closures=29
            endcase
        end
    end

    // probe0 = node_closed[119:0] (which nodes closed), probe1 = {done,ovf,closures[7:0]}
    wire [127:0] probe0 = {8'b0, node_closed};
    wire [15:0]  probe1 = {6'b0, done, ovf, closures};
    ila_0 u_ila (.clk(clk), .probe0(probe0), .probe1(probe1));
endmodule
