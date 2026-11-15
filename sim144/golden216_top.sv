`timescale 1ns/1ps
// golden216_top.sv -- 216 plates, FULL Z[phi] PAYLOAD, on a KV260.
//
// 36 x golden216_cell. Both layers in ORBIT COORDINATES, so the circulating state lands in
// SRL16E/SRLC32E instead of flip-flops. PROVEN EQUIVALENT to the shipped node-coordinate
// permutation: 0/120 mismatches on the node map AND the crossing flags, planted-error
// control fired.
//
//   labels  : 4 orbits x 30 slots x 7 bits per plate  -- the 600-cell vertex index
//   payload : 1 orbit  x 30 slots x (2*NPAIR+1) words -- Z[phi] pairs + scale
//   seam    : (a, a-b), ONE SUBTRACT per pair, an involution; ovf = a-b width check
//
// ⛔ 0 DSP, 0 BRAM, 0 CARRY8 in the engine. One injection port and one fixed tap per layer.
module golden216_top;
    localparam int NB = 7, W = 8, NPAIR = 1, NW = 2*NPAIR+1;
    localparam int NP = 6, NS = 30, NORB = 4, NCELL = 36;

    wire clk, resetn;
    bd_wrapper u_ps (.pl_clk0(clk), .pl_resetn0(resetn));
    wire rst = ~resetn;

    typedef enum logic [2:0] {S_RST, S_FILL, S_RUN, S_HOLD} st_t;
    st_t st;
    logic [2:0] st_dbg; assign st_dbg = st;
    logic [5:0] tick;
    // ⛔ fill must reach EVERY PLATE. The first version injected at plate 3'd0 only, so
    //   5 of 6 plates per cell never received externally-supplied data; their chains began
    //   at undriven registers and synthesis trimmed them (LUT/SRL/FF ratios 0.28/0.17/0.21
    //   against 36x the per-cell measurement). FOURTH instance of handing synthesis a
    //   design it can prove away. 8 bits: plate = fill[7:5], slot index = fill[4:0].
    logic [7:0] fill;
    logic       enable, lab_we, inj_we;
    logic [2:0] fill_plate;
    logic [1:0] lab_orbit;
    logic [3:0] inj_word;
    logic [NB-1:0]       lab_data;
    logic signed [W-1:0] inj_data;
    logic ovf_any;

    // ⛔ THE DATA MUST COME FROM OUTSIDE. The first version derived lab_data/inj_data
    //   from the FSM's own counter, so every cell's entire state was compile-time
    //   computable and synthesis folded it away: 13,782 LUT / 11,841 FF against 48,096 /
    //   51,012 predicted (0.29 / 0.23). Third time this watch I handed synthesis a design
    //   it could prove away. A VIO probe_out is genuinely unknown at synthesis.
    wire [5:0] vio_cell;
    wire       vio_go;
    wire [NB-1:0] vio_lab;
    wire [W-1:0]  vio_pay;
    wire [2:0]    vio_plate;
    vio_0 u_vio (.clk(clk), .probe_out0(vio_cell), .probe_out1(vio_go),
                 .probe_out2(vio_lab), .probe_out3(vio_pay), .probe_out4(vio_plate),
                 .probe_in0(st_dbg), .probe_in1(ovf_any), .probe_in2(1'b1));

    logic [NCELL-1:0][NP*NORB*NB-1:0] lt;
    logic [NCELL-1:0][NP*NW*W-1:0]    pt;
    logic [NCELL-1:0]                 co;

    genvar c;
    generate for (c = 0; c < NCELL; c++) begin : u_cell
        golden216_cell #(.NB(NB), .W(W), .NP(NP), .NS(NS), .NORB(NORB),
                         .NPAIR(NPAIR), .CID(c)) u (
            .clk(clk), .enable(enable),
            .lab_we(lab_we), .lab_plate(fill_plate), .lab_orbit(lab_orbit),
            .lab_data(lab_data ^ NB'(c)),
            .inj_we(inj_we), .inj_plate(fill_plate), .inj_word(inj_word),
            .inj_data(inj_data ^ W'(c)),
            .lab_tap(lt[c]), .pay_tap(pt[c]), .ovf(co[c]));
    end endgenerate
    always_ff @(posedge clk) ovf_any <= |co;

    // observation: mux across CELLS only (the per-cell readout is already a fixed tap)
    // ⚑ Narrow the ILA: select ONE CELL and ONE PLATE. 312 probe bits was both an IP
    //   risk and unnecessary -- the payload CIRCULATES past the tap, so a narrow window
    //   still observes everything over 30 ticks. 71 bits instead of 328.
    logic [NP*NORB*NB-1:0] lcell;
    logic [NP*NW*W-1:0]    pcell;
    always_ff @(posedge clk) begin lcell <= lt[vio_cell]; pcell <= pt[vio_cell]; end
    logic [NORB*NB-1:0] lsel;
    logic [NW*W-1:0]    psel;
    always_ff @(posedge clk) begin
        lsel <= lcell[vio_plate*NORB*NB +: NORB*NB];
        psel <= pcell[vio_plate*NW*W    +: NW*W];
    end

    // schedule: fill both layers through their single ports, then run and capture
    always_ff @(posedge clk) begin
        if (rst) begin
            st <= S_RST; tick <= '0; fill <= '0; enable <= 1'b0;
            lab_we <= 1'b0; inj_we <= 1'b0; lab_orbit <= '0; inj_word <= '0;
            fill_plate <= '0;
            lab_data <= '0; inj_data <= '0;
        end else begin
            lab_we <= 1'b0; inj_we <= 1'b0; enable <= 1'b0;
            case (st)
                S_RST:  if (vio_go) begin st <= S_FILL; fill <= '0; end
                S_FILL: begin
                            lab_we    <= 1'b1;
                            inj_we    <= 1'b1;
                            fill_plate<= fill[7:5];
                            lab_orbit <= fill[1:0];
                            inj_word  <= {2'b00, fill[1:0]};
                            lab_data  <= vio_lab  ^ NB'(fill * 7 + 1);
                            inj_data  <= vio_pay  ^ W'(fill * 13 + 5);
                            enable    <= 1'b1;
                            fill      <= fill + 8'd1;
                            if (fill == 8'd239) begin st <= S_RUN; tick <= '0; end
                        end
                S_RUN:  begin
                            enable <= 1'b1;
                            tick   <= (tick == 6'd29) ? 6'd0 : tick + 6'd1;
                        end
                S_HOLD: if (!vio_go) st <= S_RST;
            endcase
        end
    end

    // ⛔ THE ILA LICENSE IS *BASIC* AND CAPS AT 5 PROBES (Chipscope 16-620). A 6th probe
    //   fails synthesis, and in earlier runs it surfaced as a misleading cascade of
    //   "Error generated from encrypted envelope" in the ILA's encrypted sources.
    //   ⇒ 5 probes, maximum. Pack vio_plate into probe3 instead of adding a sixth.
    ila_0 u_ila (.clk(clk), .probe0(lsel), .probe1(psel), .probe2(tick),
                 .probe3({vio_plate, ovf_any, st_dbg}), .probe4(vio_cell));
endmodule
