// native_label.sv -- GENERATED. THE TICK AS WHAT IT ACTUALLY IS: A 120-STATE PERMUTATION.
// ⛔⛔⛔ WHY THIS EXISTS: I built the tick as 64 Z[phi] multiplies per pair and measured
//   5,424 LUT/pair at W=24. But the limbs NEVER EXCEED 2 BITS (measured 120/120 over a full
//   revolution) and there are only 120 states, so the tick is a RELABEL -- 7 bits -- not
//   arithmetic. My own record: "32 LUT at ANY plate count; the permutation IS wires."
//   I spent three synthesis runs measuring the expensive way to do a lookup-free relabel.
// ⛔ THIS IS NOT AN INDEX. It does not map a NAME to stored DATA -- it is the GROUP
//   OPERATION itself, a closed permutation of the carrier. The datum is still its own
//   address; what advances is the address, by the group law.
`default_nettype none
module native_label #(parameter bit INV=0, parameter int START=119) (
    input  var logic clk, rst, en,
    output var logic [6:0] lab);
  localparam logic [6:0] FWD [0:127] = '{7'd108, 7'd114, 7'd113, 7'd119, 7'd94, 7'd110, 7'd92, 7'd109, 7'd91, 7'd107, 7'd76, 7'd88, 7'd87, 7'd118, 7'd100, 7'd116, 7'd82, 7'd115, 7'd81, 7'd98, 7'd97, 7'd112, 7'd53, 7'd111, 7'd52, 7'd78, 7'd77, 7'd90, 7'd49, 7'd89, 7'd48, 7'd75, 7'd45, 7'd104, 7'd103, 7'd117, 7'd61, 7'd96, 7'd57, 7'd95, 7'd56, 7'd93, 7'd34, 7'd47, 7'd46, 7'd86, 7'd106, 7'd69, 7'd105, 7'd68, 7'd84, 7'd65, 7'd83, 7'd64, 7'd102, 7'd40, 7'd101, 7'd39, 7'd60, 7'd99, 7'd20, 7'd59, 7'd80, 7'd18, 7'd79, 7'd17, 7'd55, 7'd36, 7'd54, 7'd35, 7'd51, 7'd14, 7'd50, 7'd13, 7'd33, 7'd73, 7'd72, 7'd85, 7'd26, 7'd63, 7'd24, 7'd62, 7'd23, 7'd58, 7'd2, 7'd16, 7'd15, 7'd74, 7'd44, 7'd71, 7'd30, 7'd70, 7'd29, 7'd42, 7'd41, 7'd67, 7'd8, 7'd66, 7'd7, 7'd22, 7'd21, 7'd38, 7'd4, 7'd37, 7'd3, 7'd19, 7'd1, 7'd32, 7'd31, 7'd43, 7'd12, 7'd28, 7'd10, 7'd27, 7'd9, 7'd25, 7'd0, 7'd6, 7'd5, 7'd11, 7'd0, 7'd0, 7'd0, 7'd0, 7'd0, 7'd0, 7'd0, 7'd0};
  localparam logic [6:0] REV [0:127] = '{7'd116, 7'd106, 7'd84, 7'd104, 7'd102, 7'd118, 7'd117, 7'd98, 7'd96, 7'd114, 7'd112, 7'd119, 7'd110, 7'd73, 7'd71, 7'd86, 7'd85, 7'd65, 7'd63, 7'd105, 7'd60, 7'd100, 7'd99, 7'd82, 7'd80, 7'd115, 7'd78, 7'd113, 7'd111, 7'd92, 7'd90, 7'd108, 7'd107, 7'd74, 7'd42, 7'd69, 7'd67, 7'd103, 7'd101, 7'd57, 7'd55, 7'd94, 7'd93, 7'd109, 7'd88, 7'd32, 7'd44, 7'd43, 7'd30, 7'd28, 7'd72, 7'd70, 7'd24, 7'd22, 7'd68, 7'd66, 7'd40, 7'd38, 7'd83, 7'd61, 7'd58, 7'd36, 7'd81, 7'd79, 7'd53, 7'd51, 7'd97, 7'd95, 7'd49, 7'd47, 7'd91, 7'd89, 7'd76, 7'd75, 7'd87, 7'd31, 7'd10, 7'd26, 7'd25, 7'd64, 7'd62, 7'd18, 7'd16, 7'd52, 7'd50, 7'd77, 7'd45, 7'd12, 7'd11, 7'd29, 7'd27, 7'd8, 7'd6, 7'd41, 7'd4, 7'd39, 7'd37, 7'd20, 7'd19, 7'd59, 7'd14, 7'd56, 7'd54, 7'd34, 7'd33, 7'd48, 7'd46, 7'd9, 7'd0, 7'd7, 7'd5, 7'd23, 7'd21, 7'd2, 7'd1, 7'd17, 7'd15, 7'd35, 7'd13, 7'd3, 7'd0, 7'd0, 7'd0, 7'd0, 7'd0, 7'd0, 7'd0, 7'd0};
  always_ff @(posedge clk) begin
    if (rst)      lab <= 7'(START);       // ⛔ each instance starts at a DIFFERENT node.
                                          //   With a common start all 36 registers hold the
                                          //   same value and collapse to one -- the gate read
                                          //   ff=60 of 504. XORing the OUTPUT does not help;
                                          //   the STATE has to differ.
    else if (en)  lab <= INV ? REV[lab] : FWD[lab];
  end
endmodule
// 36 pairs = 36 up arms + 36 down arms = THE 72. Each pair starts at a DIFFERENT node, so
// no two are equivalent and nothing can be shared away.
module label72 (input var logic clk, rst, en, output var logic [36*2*7-1:0] labs);
  genvar g;
  generate for (g=0; g<36; g++) begin : p
    wire [6:0] lu, ld;
    native_label #(.INV(0), .START(g*3))      uu (.clk(clk), .rst(rst), .en(en), .lab(lu));
    native_label #(.INV(1), .START(119-g*3))  ud (.clk(clk), .rst(rst), .en(en), .lab(ld));
    assign labs[(g*2+0)*7 +: 7] = lu;
    assign labs[(g*2+1)*7 +: 7] = ld;
  end endgenerate
endmodule
`default_nettype wire
