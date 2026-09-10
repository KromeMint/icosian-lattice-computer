// Deeper-pipelined in-place C schedule. Uses golden_tick_p2 (latency LAT=5). The node
// index rides a LAT-deep shift register alongside the data, so results self-time back to
// their own slot regardless of pipeline depth. Same result as golden_machine.
module golden_machine_p2 #(
    parameter int W   = 16,
    parameter int LAT = 5     // must equal golden_tick_p2 latency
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

    wire [10:0] rbase = feed_idx * 9;
    logic signed [8*W-1:0] t_in;  logic signed [W-1:0] ts_in;
    assign t_in[0*W+:W]=mem[rbase+0]; assign t_in[1*W+:W]=mem[rbase+1];
    assign t_in[2*W+:W]=mem[rbase+2]; assign t_in[3*W+:W]=mem[rbase+3];
    assign t_in[4*W+:W]=mem[rbase+4]; assign t_in[5*W+:W]=mem[rbase+5];
    assign t_in[6*W+:W]=mem[rbase+6]; assign t_in[7*W+:W]=mem[rbase+7];
    assign ts_in       =mem[rbase+8];

    logic signed [8*W-1:0] t_out;  logic signed [W-1:0] ts_out;  logic t_ovf;
    golden_tick_p2 #(.W(W)) u_tick (
        .clk(clk), .q_in(t_in), .s_in(ts_in), .q_out(t_out), .s_out(ts_out), .ovf(t_ovf));

    // index + valid shift register, LAT deep, in lockstep with the tick data path
    logic [6:0] idxp [0:LAT-1];
    logic       vldp [0:LAT-1];

    wire [10:0] vbase = rd_idx * 9;
    assign rd_q[0*W+:W]=mem[vbase+0]; assign rd_q[1*W+:W]=mem[vbase+1];
    assign rd_q[2*W+:W]=mem[vbase+2]; assign rd_q[3*W+:W]=mem[vbase+3];
    assign rd_q[4*W+:W]=mem[vbase+4]; assign rd_q[5*W+:W]=mem[vbase+5];
    assign rd_q[6*W+:W]=mem[vbase+6]; assign rd_q[7*W+:W]=mem[vbase+7];
    assign rd_s        =mem[vbase+8];

    integer li, s;

    always_ff @(posedge clk) begin
        if (rst) begin
            st<=ST_IDLE; busy<=0; done<=0; ovf<=0; feed_idx<=0; feeding<=0; left<=0;
            scans_done<=0;
            for (s=0; s<LAT; s=s+1) vldp[s]<=0;
        end else if (load_I && st==ST_IDLE) begin
            mem[0]<=16'sd1;
            for (li=1;  li<9;     li=li+1) mem[li]<=0;
            for (li=9;  li<DEPTH; li=li+1) mem[li]<=0;
            done<=0;
        end else if (start && st==ST_IDLE && nscans!=0) begin
            st<=ST_SCAN; busy<=1; done<=0; ovf<=0;
            feed_idx<=0; feeding<=1; left<=nscans; scans_done<=0;
            for (s=0; s<LAT; s=s+1) vldp[s]<=0;
        end else if (st==ST_SCAN) begin
            // shift the index/valid pipeline
            idxp[0] <= feed_idx; vldp[0] <= feeding;
            for (s=1; s<LAT; s=s+1) begin idxp[s] <= idxp[s-1]; vldp[s] <= vldp[s-1]; end
            // advance feed pointer
            if (feeding) begin
                if (feed_idx==7'd119) feeding<=0;
                else                  feed_idx<=feed_idx+7'd1;
            end
            // write the emerging result to its own slot
            if (vldp[LAT-1]) begin
                for (li=0; li<120; li=li+1)
                    if (idxp[LAT-1]==li[6:0]) begin
                        mem[li*9+0]<=t_out[0*W+:W]; mem[li*9+1]<=t_out[1*W+:W];
                        mem[li*9+2]<=t_out[2*W+:W]; mem[li*9+3]<=t_out[3*W+:W];
                        mem[li*9+4]<=t_out[4*W+:W]; mem[li*9+5]<=t_out[5*W+:W];
                        mem[li*9+6]<=t_out[6*W+:W]; mem[li*9+7]<=t_out[7*W+:W];
                        mem[li*9+8]<=ts_out;
                    end
                ovf <= ovf | t_ovf;
                if (idxp[LAT-1]==7'd119) begin
                    scans_done <= scans_done + 5'd1;
                    if (left==5'd1) begin st<=ST_IDLE; busy<=0; done<=1; end
                    else begin left<=left-5'd1; feed_idx<=0; feeding<=1; end
                end
            end
        end
    end
endmodule
