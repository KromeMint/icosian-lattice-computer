`timescale 1ns/1ps
// Silicon harness for perm_cpu (the group-word CPU: instructions = generators as routing).
//  Loads a PROGRAM into program memory over prog_we, runs it, and captures
//  {halted, state, tick_count, pc}. The verified program (prog.hex) is a conditional loop —
//  TICK; JEQ(state==0 -> halt); JMP back; HALT — that ticks the group action to the antipode
//  (state = 0 = NEG node) and halts at tick 15. Program memory is 256 words (PA=8); this
//  program uses 4 — room for richer programs. No VIO, no PS software.
//
//  probe0[127:0] packing (LSB first): [6:0]=state  [7]=halted  [15:8]=pc  [23:16]=tick_count
module perm_cpu_top;
    localparam int NB = 7, IW = 20, PA = 8, PROGLEN = 4;

    wire clk, resetn;
    bd_wrapper u_ps (.pl_clk0(clk), .pl_resetn0(resetn));
    wire prst = ~resetn;

    logic [IW-1:0] prog_img [0:PROGLEN-1];
    initial $readmemh("prog.hex", prog_img);

    logic          rst, run, prog_we;
    logic [PA-1:0] prog_addr;
    logic [IW-1:0] prog_wdata;
    logic [NB-1:0] state;
    logic [PA-1:0] pc;
    logic          halted;
    logic [7:0]    tick_count;

    perm_cpu #(.NB(NB), .IW(IW), .PA(PA)) u_cpu (
        .clk(clk), .rst(rst), .run(run), .prog_we(prog_we),
        .prog_addr(prog_addr), .prog_wdata(prog_wdata),
        .state(state), .pc(pc), .halted(halted), .tick_count(tick_count));

    typedef enum logic [2:0] {S_RST, S_LOAD, S_SETTLE, S_GO, S_RUN, S_HOLD} st_t;
    st_t st;
    logic [7:0]    wct;
    logic [PA-1:0] lad;

    always_ff @(posedge clk) begin
        if (prst) begin
            st <= S_RST; rst <= 1'b1; run <= 1'b0; prog_we <= 1'b0;
            prog_addr <= '0; prog_wdata <= '0; wct <= 8'd0; lad <= '0;
        end else begin
            rst <= 1'b0; run <= 1'b0; prog_we <= 1'b0;
            case (st)
                S_RST:    begin rst <= 1'b1; wct <= wct + 8'd1;
                                if (wct == 8'd10) begin st <= S_LOAD; lad <= '0; end end
                S_LOAD:   begin prog_we <= 1'b1; prog_addr <= lad; prog_wdata <= prog_img[lad];
                                if (lad == PROGLEN-1) st <= S_SETTLE; else lad <= lad + 1'b1; end
                S_SETTLE: st <= S_GO;                       // let the last program write commit
                S_GO:     begin run <= 1'b1; st <= S_RUN; end
                S_RUN:    begin run <= 1'b1; if (halted) st <= S_HOLD; end
                S_HOLD:   st <= S_HOLD;                     // steady: ILA reads halted/state=0/tick=15
            endcase
        end
    end

    wire [127:0] probe0 = { 104'b0, tick_count, pc, halted, state };
    wire [7:0]   probe1 = { 7'b0, halted };
    ila_0 u_ila (.clk(clk), .probe0(probe0), .probe1(probe1));
endmodule
