// zinv3_seq.sv -- GENERATED. SEQUENTIAL Horner: ONE multiplier array, reused T-1 times.
//   IDENTICAL RESOLUTION to the unrolled form: 6 terms, WF=16, same literals.
//   max relative error 6.428e-04 on [1,phi) -- the SAME number, this is a fold in TIME.
//   the unrolled form measured 4267 CLB LUT / 454 CARRY8 (Vivado had already pruned the
//   16 dead product bits -- a pre-shifted variant synthesised to the same 4267).
// ⛔ the coefficient select is a 6-entry mux on LITERALS, not an address decode. It maps
//   a 3-bit STEP COUNTER to a constant, which is 6x18 bits of mux, not a 4320-way decode.
`default_nettype none
module zinv3_seq #(parameter int WM=18, parameter int WF=16, parameter int WE=10) (
    input  var logic clk, rst, start,
    input  var logic signed [WM-1:0] man,
    input  var logic signed [WE-1:0] e2,
    output var logic signed [2*WM-1:0] inv_man,
    output var logic signed [WE-1:0]   inv_e,
    output var logic                   e_odd, done
);
  localparam int C0 = -187039;
  localparam int C1 = 1396857;
  localparam int C2 = -4238110;
  localparam int C3 = 6578852;
  localparam int C4 = -5291208;
  localparam int C5 = 1806169;
  logic signed [WE-1:0] ehalf;
  always_comb begin
    ehalf = e2 >>> 1;
    e_odd = e2[0];
    inv_e = -(ehalf + (ehalf <<< 1));
  end
  logic signed [2*WM-1:0] h;
  logic signed [WM-1:0]   mreg;
  logic [2:0] idx;
  logic signed [2*WM-1:0] csel;
  always_comb begin
    unique case (idx)
      3'd1: csel = (2*WM)'(C1);
      3'd2: csel = (2*WM)'(C2);
      3'd3: csel = (2*WM)'(C3);
      3'd4: csel = (2*WM)'(C4);
      3'd5: csel = (2*WM)'(C5);
      default: csel = (2*WM)'(C0);
    endcase
  end
  // THE ONE ARRAY. Every step uses this and only this.
  wire signed [3*WM-1:0] pr = (3*WM)'(h) * (3*WM)'(mreg);
  always_ff @(posedge clk) begin
    if (rst) begin h <= (2*WM)'(C0); idx <= 3'd0; done <= 1'b0; mreg <= '0; end
    else if (start) begin h <= (2*WM)'(C0); idx <= 3'd1; done <= 1'b0; mreg <= man; end
    else if (idx != 3'd0 && idx <= 3'd5) begin
      h   <= (2*WM)'(pr >>> WF) + csel;
      idx <= (idx == 3'd5) ? 3'd0 : idx + 3'd1;
      done <= (idx == 3'd5);
    end else done <= 1'b0;
  end
  assign inv_man = h;
endmodule
`default_nettype wire
