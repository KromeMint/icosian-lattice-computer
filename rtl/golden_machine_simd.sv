// SIMD in-place C schedule: N pipelined tick engines (golden_tick_p3, latency LAT) run
// N nodes every cycle. 120 = N * NG groups; a scan feeds NG groups instead of 120 nodes.
// The GROUP index rides a LAT-deep shift register so each group's N results self-time back
// to their N slots. Same result as golden_machine. N must divide 120.
module golden_machine_simd #(
    parameter int W   = 16,
    parameter int N   = 8,     // engines / nodes per cycle (must divide 120)
    parameter int LAT = 6      // golden_tick_p3 latency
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
    localparam int NG    = 120 / N;   // groups per scan
    logic signed [W-1:0] mem [0:DEPTH-1];
    initial $readmemh("generated/machine_init.hex", mem);

    logic [7:0] feed_g;      // current group being fed (0..NG-1)
    logic       feeding;
    logic [4:0] left;
    logic [1:0] st;
    localparam logic [1:0] ST_IDLE=2'd0, ST_SCAN=2'd1;

    // N engines: engine e handles node (feed_g*N + e)
    wire signed [8*W-1:0] e_out [0:N-1];
    wire signed [W-1:0]   e_sout[0:N-1];
    wire                  e_ovf [0:N-1];
    genvar e; integer k, li, s, ee;
    generate
        for (e=0; e<N; e=e+1) begin : ENG
            wire [10:0] fbase = (feed_g*N + e) * 9;
            wire signed [8*W-1:0] qin;  wire signed [W-1:0] sin;
            assign qin[0*W+:W]=mem[fbase+0]; assign qin[1*W+:W]=mem[fbase+1];
            assign qin[2*W+:W]=mem[fbase+2]; assign qin[3*W+:W]=mem[fbase+3];
            assign qin[4*W+:W]=mem[fbase+4]; assign qin[5*W+:W]=mem[fbase+5];
            assign qin[6*W+:W]=mem[fbase+6]; assign qin[7*W+:W]=mem[fbase+7];
            assign sin        =mem[fbase+8];
            golden_tick_p3 #(.W(W)) u_tick (
                .clk(clk), .q_in(qin), .s_in(sin),
                .q_out(e_out[e]), .s_out(e_sout[e]), .ovf(e_ovf[e]));
        end
    endgenerate

    // group + valid shift register, LAT deep
    logic [7:0] gp [0:LAT-1];
    logic       vp [0:LAT-1];

    // read port
    wire [10:0] vbase = rd_idx * 9;
    assign rd_q[0*W+:W]=mem[vbase+0]; assign rd_q[1*W+:W]=mem[vbase+1];
    assign rd_q[2*W+:W]=mem[vbase+2]; assign rd_q[3*W+:W]=mem[vbase+3];
    assign rd_q[4*W+:W]=mem[vbase+4]; assign rd_q[5*W+:W]=mem[vbase+5];
    assign rd_q[6*W+:W]=mem[vbase+6]; assign rd_q[7*W+:W]=mem[vbase+7];
    assign rd_s        =mem[vbase+8];

    // OR of the N engines' ovf, this cycle
    logic any_ovf;
    always_comb begin any_ovf = 1'b0; for (ee=0; ee<N; ee=ee+1) any_ovf = any_ovf | e_ovf[ee]; end

    always_ff @(posedge clk) begin
        if (rst) begin
            st<=ST_IDLE; busy<=0; done<=0; ovf<=0; feed_g<=0; feeding<=0; left<=0;
            scans_done<=0;
            for (s=0;s<LAT;s=s+1) vp[s]<=0;
        end else if (load_I && st==ST_IDLE) begin
            mem[0]<=16'sd1;
            for (li=1;  li<9;     li=li+1) mem[li]<=0;
            for (li=9;  li<DEPTH; li=li+1) mem[li]<=0;
            done<=0;
        end else if (start && st==ST_IDLE && nscans!=0) begin
            st<=ST_SCAN; busy<=1; done<=0; ovf<=0;
            feed_g<=0; feeding<=1; left<=nscans; scans_done<=0;
            for (s=0;s<LAT;s=s+1) vp[s]<=0;
        end else if (st==ST_SCAN) begin
            // shift group/valid pipeline
            gp[0]<=feed_g; vp[0]<=feeding;
            for (s=1;s<LAT;s=s+1) begin gp[s]<=gp[s-1]; vp[s]<=vp[s-1]; end
            // advance feed group
            if (feeding) begin
                if (feed_g==NG-1) feeding<=0;
                else              feed_g<=feed_g+8'd1;
            end
            // write the emerging group's N results to their N slots
            if (vp[LAT-1]) begin
                for (li=0; li<NG; li=li+1)
                    if (gp[LAT-1]==li[7:0]) begin
                        for (ee=0; ee<N; ee=ee+1) begin
                            mem[(li*N+ee)*9+0]<=e_out[ee][0*W+:W]; mem[(li*N+ee)*9+1]<=e_out[ee][1*W+:W];
                            mem[(li*N+ee)*9+2]<=e_out[ee][2*W+:W]; mem[(li*N+ee)*9+3]<=e_out[ee][3*W+:W];
                            mem[(li*N+ee)*9+4]<=e_out[ee][4*W+:W]; mem[(li*N+ee)*9+5]<=e_out[ee][5*W+:W];
                            mem[(li*N+ee)*9+6]<=e_out[ee][6*W+:W]; mem[(li*N+ee)*9+7]<=e_out[ee][7*W+:W];
                            mem[(li*N+ee)*9+8]<=e_sout[ee];
                        end
                    end
                ovf <= ovf | any_ovf;
                if (gp[LAT-1]==NG-1) begin
                    scans_done <= scans_done + 5'd1;
                    if (left==5'd1) begin st<=ST_IDLE; busy<=0; done<=1; end
                    else begin left<=left-5'd1; feed_g<=0; feeding<=1; end
                end
            end
        end
    end
endmodule
