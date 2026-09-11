// Golden register-ISA CPU: general exact ℤ[φ] arithmetic + control flow, on the verified
// golden ALU. The RTL realization of machine/Lattice_Machine_emulator.py's ISA. ASSEMBLES
// golden_add/golden_mul; authors only the register file, decode, flags, and control.
//
//   32 golden registers (each {a[W], b[W]} = a + b*phi), loadable program memory, PC,
//   flags {zero, sign} from CMP (the comparative sign-split).
//
// Instruction encoding (IW=32):
//   [31:27] op   [26:22] rd   [21:17] rs   [16:12] rt   [11:0] imm (signed)
//   LOADI rd,imm(=a),rt(=b) : reg[rd] = (imm, rt)      GNEG rd,rs   : reg[rd] = -reg[rs]
//   MOV   rd,rs             : reg[rd] = reg[rs]         GADD/GSUB/GMUL rd,rs,rt
//   CMP   rs,rt : flags from reg[rs]-reg[rt]           JMP/JZ/JNZ/JLT/JGT imm(=target)
//   TICK  is deferred (fractional fold); not needed by the integer reference programs.
module golden_reg_cpu #(
    parameter int W  = 32,
    parameter int IW = 32,
    parameter int PA = 8
)(
    input  logic          clk,
    input  logic          rst,          // inits regs/pc/halted (not the program)
    input  logic          run,
    input  logic          prog_we,
    input  logic [PA-1:0] prog_addr,
    input  logic [IW-1:0] prog_wdata,
    output logic [PA-1:0] pc,
    output logic          halted,
    output logic          zflag,
    output logic          sflag_neg,    // sign < 0
    output logic signed [W-1:0] r_out_a, // reg[out_sel] for readout
    output logic signed [W-1:0] r_out_b,
    input  logic [4:0]    out_sel
);
    localparam logic [4:0] OP_LOADI=0, OP_MOV=1, OP_GADD=2, OP_GSUB=3, OP_GMUL=4,
                           OP_GNEG=5, OP_CMP=6, OP_JMP=7, OP_JZ=8, OP_JNZ=9,
                           OP_JLT=10, OP_JGT=11, OP_HALT=12;

    logic [IW-1:0] prog [0:(1<<PA)-1];
    always_ff @(posedge clk) if (prog_we) prog[prog_addr] <= prog_wdata;

    logic signed [W-1:0] ra [0:31];
    logic signed [W-1:0] rb [0:31];

    logic [IW-1:0] instr; assign instr = prog[pc];
    logic [4:0] op, rd, rs, rt;
    logic signed [11:0] imm;
    assign op = instr[31:27]; assign rd = instr[26:22];
    assign rs = instr[21:17]; assign rt = instr[16:12];
    assign imm = instr[11:0];

    // golden ALU (combinational, instantiated verified modules)
    wire signed [W-1:0] add_a, add_b; wire aovf;
    golden_add #(.W(W)) u_add (.a(ra[rs]), .b(rb[rs]), .c(ra[rt]), .d(rb[rt]),
                               .ya(add_a), .yb(add_b), .ovf(aovf));
    wire signed [W-1:0] sub_a = ra[rs] - ra[rt];
    wire signed [W-1:0] sub_b = rb[rs] - rb[rt];
    wire signed [W-1:0] mul_a, mul_b; wire movf;
    golden_mul #(.W(W)) u_mul (.a(ra[rs]), .b(rb[rs]), .c(ra[rt]), .d(rb[rt]),
                               .ya(mul_a), .yb(mul_b), .ovf(movf));

    // CMP: exact zero + exact sign of (reg[rs]-reg[rt]) = da + db*phi.
    //   2*(da+db*phi) = (2da+db) + db*sqrt5.  sign of s + t*sqrt5, s=2da+db, t=db.
    wire signed [W-1:0]   da = sub_a, db = sub_b;
    wire                  is_zero = (da == '0) && (db == '0);
    wire signed [W+1:0]   s = ($signed({{2{da[W-1]}},da}) <<< 1) + $signed({{2{db[W-1]}},db});
    wire signed [W+1:0]   t = $signed({{2{db[W-1]}},db});
    wire signed [2*W+4:0] s2 = s*s, t2_5 = (t*t) * 5;
    logic neg;
    always_comb begin
        if (is_zero)            neg = 1'b0;
        else if (t == 0)        neg = (s < 0);
        else if (s == 0)        neg = (t < 0);
        else if (s > 0 && t > 0) neg = 1'b0;
        else if (s < 0 && t < 0) neg = 1'b1;
        else if (s > 0 && t < 0) neg = (s2 < t2_5);   // s + t√5 < 0  iff  s^2 < 5t^2
        else                     neg = (s2 > t2_5);   // s<0,t>0: <0 iff |s|>t√5 iff s^2>5t^2
    end

    assign r_out_a = ra[out_sel];
    assign r_out_b = rb[out_sel];

    integer i;
    logic branch;
    always_comb begin
        branch = 1'b0;
        case (op)
            OP_JMP: branch = 1'b1;
            OP_JZ:  branch = zflag;
            OP_JNZ: branch = !zflag;
            OP_JLT: branch = sflag_neg;
            OP_JGT: branch = !sflag_neg && !zflag;
            default: branch = 1'b0;
        endcase
    end

    always_ff @(posedge clk) begin
        if (rst) begin
            pc <= '0; halted <= 1'b0; zflag <= 1'b0; sflag_neg <= 1'b0;
            for (i = 0; i < 32; i = i + 1) begin ra[i] <= '0; rb[i] <= '0; end
        end else if (run && !halted) begin
            case (op)
                OP_LOADI: begin ra[rd] <= $signed(imm); rb[rd] <= $signed(rt); pc <= pc + 1'b1; end
                OP_MOV:   begin ra[rd] <= ra[rs]; rb[rd] <= rb[rs]; pc <= pc + 1'b1; end
                OP_GADD:  begin ra[rd] <= add_a; rb[rd] <= add_b; pc <= pc + 1'b1; end
                OP_GSUB:  begin ra[rd] <= sub_a; rb[rd] <= sub_b; pc <= pc + 1'b1; end
                OP_GMUL:  begin ra[rd] <= mul_a; rb[rd] <= mul_b; pc <= pc + 1'b1; end
                OP_GNEG:  begin ra[rd] <= -ra[rs]; rb[rd] <= -rb[rs]; pc <= pc + 1'b1; end
                OP_CMP:   begin zflag <= is_zero; sflag_neg <= neg; pc <= pc + 1'b1; end
                OP_HALT:  halted <= 1'b1;
                default:  pc <= branch ? imm[PA-1:0] : pc + 1'b1;  // jumps
            endcase
        end
    end
endmodule
