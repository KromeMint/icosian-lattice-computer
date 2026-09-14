`timescale 1ns/1ps
// Interactive MANIPULATION console (fabric side). PS clock; a VIO lets the host drive, live over
// JTAG: the lag k (relative group element C^k), a runtime injection (node+value), free-run, and a
// soft reset -- and read back the comparator diff (inject vs C^lag(base)) and the tick phase.
// Datapath = base arm + injectable arm + lag_barrel + comparator (all silicon-proven pieces).
module manip_top;
    localparam int NB=7;
    wire clk, resetn;
    bd_wrapper u_ps (.pl_clk0(clk), .pl_resetn0(resetn));

    // VIO-driven controls (host -> fabric). lag is 7-bit (only 0..15 used) to dodge the VIO
    // first-probe width bug that made a 4-bit probe_out0 synthesize as 1-bit.
    wire [6:0] lag7; wire inj_en, run, arst; wire [6:0] inj_node, inj_val;
    wire [3:0] lag = lag7[3:0];
    wire [6:0] rd_node;                       // addressed sampler: which node to read
    wire rst = ~resetn | arst;

    logic loaded; always_ff @(posedge clk) loaded <= rst ? 1'b0 : 1'b1;
    wire load = ~loaded & ~rst;
    logic [120*NB-1:0] seed, base_s, inj_s, lagged;
    genvar n; generate for (n=0;n<120;n=n+1) assign seed[n*NB +: NB]=n[NB-1:0]; endgenerate

    perm_inject_arm #(.NB(NB)) u_base (.clk,.rst,.load,.enable(run),
        .seed(seed),.inj_en(1'b0),.inj_node(7'd0),.inj_val('0),.state(base_s));
    perm_inject_arm #(.NB(NB)) u_inj (.clk,.rst,.load,.enable(run),
        .seed(seed),.inj_en(inj_en & run),.inj_node(inj_node),.inj_val(inj_val[NB-1:0]),.state(inj_s));
    lag_barrel #(.NB(NB),.KMAX(16)) u_lag (.s0(base_s),.k(lag),.sk(lagged));

    logic [7:0] diff_count;
    always_comb begin
        diff_count = 8'd0;
        for (int m=0;m<120;m++) diff_count = diff_count + {7'd0,(inj_s[m*NB +: NB]!=lagged[m*NB +: NB])};
    end
    // tick phase (mod 30) for readback
    logic [7:0] phase;
    always_ff @(posedge clk) begin
        if (rst) phase<=8'd0;
        else if (run) phase <= (phase==8'd29)?8'd0:phase+8'd1;
    end

    // addressed sampler: labels at rd_node from the base arm, inject arm, and the C^lag(base) view.
    // Off-chip these become the fringe (overlap via the codebook) -- the quantum-like observable.
    wire [6:0] rd_base = base_s[rd_node*NB +: NB];
    wire [6:0] rd_inj  = inj_s [rd_node*NB +: NB];
    wire [6:0] rd_lag  = lagged[rd_node*NB +: NB];

    // DUMMY probes at index 0 (both directions) absorb the Xilinx VIO index-0 width bug;
    // all real signals live at index >= 1.
    wire dummy_o;
    vio_0 u_vio (.clk(clk),
        .probe_out0(dummy_o),
        .probe_out1(lag7), .probe_out2(inj_en), .probe_out3(inj_node), .probe_out4(inj_val),
        .probe_out5(run), .probe_out6(arst), .probe_out7(rd_node),
        .probe_in0(1'b0),
        .probe_in1(diff_count), .probe_in2(phase),
        .probe_in3(rd_base), .probe_in4(rd_inj), .probe_in5(rd_lag));
endmodule
