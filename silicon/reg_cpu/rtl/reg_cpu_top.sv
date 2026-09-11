`timescale 1ns/1ps
// Silicon harness for golden_reg_cpu (the register-ISA CPU: general exact ℤ[φ] arithmetic).
//  Loads the factorial(5) program (prog_fact.hex), runs it, captures the result register.
//  Expected on the fabric: halted, reg1 = (120,0) = 120, zflag=1. 256-word program memory;
//  factorial uses 10 -- room for larger programs (fibonacci, phi^2==phi+1, etc.). No VIO.
//
//  probe0[127:0] packing (LSB first): [0]=halted [1]=zflag [9:2]=pc
//                                     [41:10]=r_out_a [73:42]=r_out_b
module reg_cpu_top;
    localparam int W = 32, IW = 32, PA = 8, PROGLEN = 10;
    localparam logic [4:0] RESULT_REG = 5'd1;   // factorial result is in reg1

    wire clk, resetn;
    bd_wrapper u_ps (.pl_clk0(clk), .pl_resetn0(resetn));
    wire prst = ~resetn;

    logic [IW-1:0] prog_img [0:PROGLEN-1];
    initial $readmemh("prog_fact.hex", prog_img);

    logic          rst, run, prog_we;
    logic [PA-1:0] prog_addr;
    logic [IW-1:0] prog_wdata;
    logic [PA-1:0] pc;
    logic          halted, zflag, sflag_neg;
    logic signed [W-1:0] r_out_a, r_out_b;

    golden_reg_cpu #(.W(W), .IW(IW), .PA(PA)) u_cpu (
        .clk(clk), .rst(rst), .run(run), .prog_we(prog_we),
        .prog_addr(prog_addr), .prog_wdata(prog_wdata),
        .pc(pc), .halted(halted), .zflag(zflag), .sflag_neg(sflag_neg),
        .r_out_a(r_out_a), .r_out_b(r_out_b), .out_sel(RESULT_REG));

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
                S_SETTLE: st <= S_GO;
                S_GO:     begin run <= 1'b1; st <= S_RUN; end
                S_RUN:    begin run <= 1'b1; if (halted) st <= S_HOLD; end
                S_HOLD:   st <= S_HOLD;
            endcase
        end
    end

    wire [127:0] probe0 = { 54'b0, r_out_b, r_out_a, pc, zflag, halted };
    wire [7:0]   probe1 = { 6'b0, zflag, halted };
    ila_0 u_ila (.clk(clk), .probe0(probe0), .probe1(probe1));
endmodule
