// Pipelined in-place holonomic C schedule. Same result as golden_machine (C applied to
// all 120 nodes per scan), but the tick is golden_tick_p (3-stage pipeline) fed one node
// per cycle. The node index rides a 3-deep shift register alongside the data pipeline, so
// each result writes back to exactly the slot it came from — self-timing, no hardcoded L.
// In-place is safe: node i is READ at feed-cycle i and WRITTEN 3 cycles later; every node
// is read once before its own write, and scans don't overlap (pipeline drains each scan).
module golden_machine_p #(
    parameter int W = 16
) (
    input  logic                  clk,
    input  logic                  rst,
    input  logic                  load_I,
    input  logic                  start,
    input  logic [4:0]            nscans,
    output logic                  busy,
    output logic                  done,
    output logic                  ovf,
    input  logic [6:0]            rd_idx,
    output logic signed [8*W-1:0] rd_q,
    output logic signed [W-1:0]   rd_s,
    output logic [4:0]            scans_done
);
    localparam int DEPTH = 120 * 9;
    logic signed [W-1:0] mem [0:DEPTH-1];
    initial $readmemh("generated/machine_init.hex", mem);

    logic [6:0] feed_idx;
    logic       feeding;
    logic [4:0] left;
    logic [1:0] st;
    localparam logic [1:0] ST_IDLE = 2'd0, ST_SCAN = 2'd1;

    // feed read (combinational, variable index — read is fine in iverilog)
    wire [10:0] rbase = feed_idx * 9;
    logic signed [8*W-1:0] t_in;  logic signed [W-1:0] ts_in;
    assign t_in[0*W+:W]=mem[rbase+0]; assign t_in[1*W+:W]=mem[rbase+1];
    assign t_in[2*W+:W]=mem[rbase+2]; assign t_in[3*W+:W]=mem[rbase+3];
    assign t_in[4*W+:W]=mem[rbase+4]; assign t_in[5*W+:W]=mem[rbase+5];
    assign t_in[6*W+:W]=mem[rbase+6]; assign t_in[7*W+:W]=mem[rbase+7];
    assign ts_in       =mem[rbase+8];

    // 3-stage pipelined tick
    logic signed [8*W-1:0] t_out;  logic signed [W-1:0] ts_out;  logic t_ovf;
    golden_tick_p #(.W(W)) u_tick (
        .clk(clk), .q_in(t_in), .s_in(ts_in), .q_out(t_out), .s_out(ts_out), .ovf(t_ovf));

    // index + valid shift register, 3 deep, matches the tick's 3 register stages
    logic [6:0] idx1, idx2, idx3;
    logic       vld1, vld2, vld3;

    // read port (combinational)
    wire [10:0] vbase = rd_idx * 9;
    assign rd_q[0*W+:W]=mem[vbase+0]; assign rd_q[1*W+:W]=mem[vbase+1];
    assign rd_q[2*W+:W]=mem[vbase+2]; assign rd_q[3*W+:W]=mem[vbase+3];
    assign rd_q[4*W+:W]=mem[vbase+4]; assign rd_q[5*W+:W]=mem[vbase+5];
    assign rd_q[6*W+:W]=mem[vbase+6]; assign rd_q[7*W+:W]=mem[vbase+7];
    assign rd_s        =mem[vbase+8];

    integer li;

    always_ff @(posedge clk) begin
        if (rst) begin
            st<=ST_IDLE; busy<=0; done<=0; ovf<=0; feed_idx<=0; feeding<=0; left<=0;
            vld1<=0; vld2<=0; vld3<=0; scans_done<=0;
        end else if (load_I && st==ST_IDLE) begin
            mem[0]<=16'sd1;
            for (li=1;  li<9;     li=li+1) mem[li]<=0;
            for (li=9;  li<DEPTH; li=li+1) mem[li]<=0;
            done<=0;
        end else if (start && st==ST_IDLE && nscans!=0) begin
            st<=ST_SCAN; busy<=1; done<=0; ovf<=0;
            feed_idx<=0; feeding<=1; left<=nscans;
            vld1<=0; vld2<=0; vld3<=0; scans_done<=0;
        end else if (st==ST_SCAN) begin
            // shift the index/valid pipeline in lockstep with golden_tick_p's data
            vld1 <= feeding; idx1 <= feed_idx;
            vld2 <= vld1;    idx2 <= idx1;
            vld3 <= vld2;    idx3 <= idx2;
            // advance the feed pointer
            if (feeding) begin
                if (feed_idx==7'd119) feeding<=0;
                else                  feed_idx<=feed_idx+7'd1;
            end
            // write the emerging result to its own slot (iverilog-safe indexed write)
            if (vld3) begin
                for (li=0; li<120; li=li+1)
                    if (idx3==li[6:0]) begin
                        mem[li*9+0]<=t_out[0*W+:W]; mem[li*9+1]<=t_out[1*W+:W];
                        mem[li*9+2]<=t_out[2*W+:W]; mem[li*9+3]<=t_out[3*W+:W];
                        mem[li*9+4]<=t_out[4*W+:W]; mem[li*9+5]<=t_out[5*W+:W];
                        mem[li*9+6]<=t_out[6*W+:W]; mem[li*9+7]<=t_out[7*W+:W];
                        mem[li*9+8]<=ts_out;
                    end
                ovf <= ovf | t_ovf;
                // last node of the scan just wrote -> scan complete
                if (idx3==7'd119) begin
                    scans_done <= scans_done + 5'd1;
                    if (left==5'd1) begin st<=ST_IDLE; busy<=0; done<=1; end
                    else begin left<=left-5'd1; feed_idx<=0; feeding<=1; end
                end
            end
        end
    end
endmodule
