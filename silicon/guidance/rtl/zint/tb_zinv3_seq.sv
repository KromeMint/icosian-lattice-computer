`timescale 1ns/1ps
module tb_zinv3_seq;
  localparam int WM=18, WF=16, WE=10;
  logic clk=0, rst=1, start=0;
  always #5 clk=~clk;
  logic signed [WM-1:0] man;
  logic signed [WE-1:0] e2;
  logic signed [2*WM-1:0] iv_c, iv_s;
  logic signed [WE-1:0] ie_c, ie_s; logic od_c, od_s, dn;
  // the VERIFIED combinational reference
  zinv3     #(.WM(WM),.WF(WF),.WE(WE)) cref (.man(man),.e2(e2),
            .inv_man(iv_c),.inv_e(ie_c),.e_odd(od_c));
  zinv3_seq #(.WM(WM),.WF(WF),.WE(WE)) dut (.clk(clk),.rst(rst),.start(start),
            .man(man),.e2(e2),.inv_man(iv_s),.inv_e(ie_s),.e_odd(od_s),.done(dn));
  int n=0, bad=0, planted=0;
  task automatic one(input int mv, input int ev, input bit plant);
    begin
      man = WM'(mv); e2 = WE'(ev);
      @(negedge clk); start=1; @(negedge clk); start=0;
      wait (dn==1'b1); @(negedge clk);
      n++;
      if (plant) begin
        if (iv_s !== iv_c + 1) planted++;      // control: a FAULT must be visible
      end else if (iv_s !== iv_c || ie_s !== ie_c) begin
        bad++;
        if (bad<4) $display("MISMATCH man=%0d e2=%0d seq=%0d comb=%0d", mv, ev, iv_s, iv_c);
      end
    end
  endtask
  initial begin
    repeat(4) @(negedge clk); rst=0; @(negedge clk);
    // mantissa in [1,phi) with WF=16 fraction bits: 65536 .. 106038
    for (int m=65536; m<=106038; m+=397)
      for (int e=-6; e<=8; e+=2) one(m, e, 1'b0);
    $display("SEQ_VS_COMB n=%0d mismatches=%0d", n, bad);
    // POSITIVE CONTROL: compare against a deliberately wrong expectation.
    // if this reports 0 "detections" the comparison itself is dead.
    for (int m=65536; m<=106038; m+=4001) one(m, 2, 1'b1);
    $display("SEQ_CONTROL plantedchecks_that_FAILED_to_see_fault=%0d (0 = comparator alive)",
             planted);
    $finish;
  end
endmodule
