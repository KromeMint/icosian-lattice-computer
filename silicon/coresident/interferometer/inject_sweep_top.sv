`timescale 1ns/1ps
// DECOHERENCE / inject-propagation readout (ILA, no VIO). Exercises the on-die INJECT path.
// Two forward arms run in lock-step from the identity seed: u_clean (never injected) and u_fault
// (a one-shot fault injected at the t=0->1 tick). A looping FSM sweeps sel in {Q8-node, phi-node}
// x tick t=0..29 x node=0..119, freezing the arms during each 120-node scan and advancing one tick
// between scans. The ILA captures {valid, sel, t, node, rd_fault, rd_clean}; off-chip, keep valid=1
// and the set of nodes where fault != clean is the fault FOOTPRINT. Framework claim under test:
// a fault is CONFINED to the tick-loop of its injection node (exactly that 30-node orbit; the other
// 90 nodes never differ), Q8-class or phi-class per the injection node -> the seam is the fault edge.
//   probe0 = { valid, sel, t[4:0], node[6:0], rd_fault[6:0], rd_clean[6:0] } (28 bits, exact width)
module inject_sweep_top;
    localparam int NB = 7;
    localparam logic [6:0] INJ_Q8  = 7'd60;   // a Q8 node   (Q8-class loops {0,3})
    localparam logic [6:0] INJ_PHI = 7'd65;   // a phi-lane node (phi-class loops {1,2})
    localparam logic [6:0] INJ_VAL = 7'd127;  // out-of-range marker: clean never carries it
    localparam logic [1:0] LOAD=2'b00, SCAN=2'b01, ADV=2'b10;

    wire clk, resetn;
    bd_wrapper u_ps (.pl_clk0(clk), .pl_resetn0(resetn));
    wire rst = ~resetn;

    logic [120*NB-1:0] seed;
    genvar n; generate for (n=0;n<120;n=n+1) assign seed[n*NB +: NB]=n[NB-1:0]; endgenerate

    logic [1:0] phase; logic sel; logic [4:0] t; logic [6:0] node;
    logic booted; always_ff @(posedge clk) booted <= rst ? 1'b0 : 1'b1;

    always_ff @(posedge clk) begin
        if (rst | ~booted) begin
            phase<=LOAD; sel<=1'b0; t<=5'd0; node<=7'd0;
        end else case (phase)
            LOAD: begin phase<=SCAN; node<=7'd0; end
            SCAN: if (node==7'd119) begin node<=7'd0; phase<=ADV; end else node<=node+7'd1;
            ADV:  begin
                      if (t==5'd29) begin t<=5'd0; sel<=~sel; phase<=LOAD; end
                      else          begin t<=t+5'd1;         phase<=SCAN; end
                      node<=7'd0;
                  end
            default: phase<=LOAD;
        endcase
    end

    wire load   = (phase==LOAD);
    wire enable = (phase==ADV);
    wire do_inj = (phase==ADV) & (t==5'd0);   // one-shot fault on the first tick of each sel
    wire valid  = (phase==SCAN);
    wire [6:0] inj_node = sel ? INJ_PHI : INJ_Q8;

    logic [120*NB-1:0] clean_s, fault_s;
    perm_inject_arm #(.NB(NB)) u_clean (.clk,.rst,.load,.enable(enable),
        .seed(seed),.inj_en(1'b0),.inj_node(7'd0),.inj_val('0),.state(clean_s));
    perm_inject_arm #(.NB(NB)) u_fault (.clk,.rst,.load,.enable(enable),
        .seed(seed),.inj_en(do_inj),.inj_node(inj_node),.inj_val(INJ_VAL),.state(fault_s));

    wire [6:0] rd_clean = clean_s[node*NB +: NB];
    wire [6:0] rd_fault = fault_s[node*NB +: NB];
    wire [27:0] probe0 = {valid, sel, t, node, rd_fault, rd_clean}; // 1+1+5+7+7+7 = 28, matches ILA
    ila_0 u_ila (.clk(clk), .probe0(probe0));
endmodule
