// 120-node file + seam view of 107-118. PHYS-0040: view, not a copy.
// Load vertices (s=1). Seam round-trips. Sequential tick preserves WHERE=WHAT.
module golden_carrier_tb;
    localparam int W = 32;
    localparam int NW = 9*W;

    logic signed [120*NW-1:0] state;
    logic signed [12*NW-1:0]  sraw, sac, sbk;
    logic                     sovf;
    golden_carrier #(.W(W)) dut (
        .state(state),
        .seam_raw(sraw), .seam_across(sac), .seam_back(sbk),
        .seam_ovf(sovf)
    );

    logic signed [8*W-1:0] t_in, t_out;
    logic signed [W-1:0]   ts_in, ts_out;
    logic                  tovf;
    golden_tick #(.W(W)) u_tick (
        .q_in(t_in), .s_in(ts_in), .q_out(t_out), .s_out(ts_out), .ovf(tovf)
    );

    logic [31:0] verts [0:959];
    logic [7:0]  perm  [0:119];
    integer i, k, fails, dest;

    task automatic pack_node;
        input integer idx;
        input integer s;
        input integer base; // verts index * 8
        begin
            for (k = 0; k < 8; k = k + 1)
                state[idx*NW + k*W +: W] = verts[base + k];
            state[idx*NW + 8*W +: W] = s;
        end
    endtask

    initial begin
        fails = 0;
        state = '0;
        $readmemh("generated/vertices.hex", verts);
        $readmemh("generated/perm.hex", perm);
        for (i = 0; i < 120; i = i + 1)
            pack_node(i, 1, i*8);
        #1;
        if (sovf !== 1'b0) begin
            $display("FAIL seam ovf on load");
            fails = fails + 1;
        end
        if (sbk !== sraw) begin
            $display("FAIL seam view not involution on load");
            fails = fails + 1;
        end else $display("SEAM VIEW: 12-node round-trip on 107-118 (load)");

        // sequential one tick per node; write back; WHERE=WHAT
        for (i = 0; i < 120; i = i + 1) begin
            t_in = '0;
            for (k = 0; k < 8; k = k + 1)
                t_in[k*W +: W] = state[i*NW + k*W +: W];
            ts_in = state[i*NW + 8*W +: W];
            #1;
            dest = perm[i];
            for (k = 0; k < 8; k = k + 1) begin
                if ((t_out[k*W +: W] <<< 1) !== (verts[dest*8 + k] <<< ts_out)) begin
                    $display("FAIL tick i=%0d lane=%0d", i, k);
                    fails = fails + 1;
                end
                state[i*NW + k*W +: W] = t_out[k*W +: W];
            end
            state[i*NW + 8*W +: W] = ts_out;
        end
        #1;
        if (sbk !== sraw) begin
            $display("FAIL seam view not involution after tick");
            fails = fails + 1;
        end else $display("SEAM VIEW: still involution after 120 ticks");
        if (sovf !== 1'b0) begin
            $display("FAIL seam ovf after tick");
            fails = fails + 1;
        end

        if (fails != 0) begin
            $display("CARRIER: FAIL fails=%0d", fails);
            $fatal(1);
        end
        $display("CARRIER: 120-node file, seam view 107-118, WHERE=WHAT held");
        $finish;
    end
endmodule
