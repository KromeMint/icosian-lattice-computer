// Self-checking TB (verilator --binary --timing) for the injectable-vs-base perm instrument.
//  - no injection      -> diff_count stays 0, sticky stays 0 (self-cert; comparator not stuck-on).
//  - inject one node    -> sticky fires; the corrupted value rides its orbit, so the diff FOOTPRINT
//                          (union of diff_mask over time) = 30 nodes = confined to ONE tick-loop.
`timescale 1ns/1ps
module tb_perm_inject;
  localparam int NB=7;
  logic clk=0, rst, enable, inj_en; logic [6:0] inj_node; logic [NB-1:0] inj_val;
  logic [119:0] diff_mask; logic [7:0] diff_count; logic sticky_diff;
  always #5 clk=~clk;
  perm_inject_top #(.NB(NB)) dut(.clk,.rst,.enable,.inj_en,.inj_node,.inj_val,
                                 .diff_mask,.diff_count,.sticky_diff);
  integer fails=0, m; logic [119:0] footprint; integer maxcount;

  task automatic run_exp(input logic doinj, input integer node, input integer inj_at, input integer T);
    begin
      rst=1; enable=0; inj_en=0; inj_node=0; inj_val=0; @(posedge clk); @(posedge clk);
      rst=0; enable=1; footprint=120'd0; maxcount=0;
      for (integer t=0;t<T;t=t+1) begin
        inj_en = (doinj && t==inj_at);
        inj_node = node[6:0]; inj_val = 7'd127;   // force an out-of-range label => guaranteed diff
        @(posedge clk); #1;
        footprint = footprint | diff_mask;
        if (diff_count>maxcount) maxcount=diff_count;
      end
    end
  endtask
  function automatic integer popcount(input logic [119:0] v);
    begin popcount=0; for (m=0;m<120;m=m+1) popcount=popcount+v[m]; end
  endfunction

  initial begin
    // no injection
    run_exp(1'b0, 0, 0, 40);
    $display("NO-INJECT : maxcount=%0d(want0) sticky=%0d(want0) footprint=%0d(want0)",
             maxcount, sticky_diff, popcount(footprint));
    if (maxcount!=0)         begin $display("  FAIL: diff without injection"); fails++; end
    if (sticky_diff!==1'b0)  begin $display("  FAIL: sticky set without injection"); fails++; end

    // inject a loop-0 node
    run_exp(1'b1, 0, 5, 60);
    $display("INJECT n0 : sticky=%0d(want1) footprint=%0d(want30, loop-confined)", sticky_diff, popcount(footprint));
    if (sticky_diff!==1'b1)  begin $display("  FAIL: sticky did not fire on injection"); fails++; end
    if (popcount(footprint)!=30) begin $display("  FAIL: footprint not confined to one 30-loop"); fails++; end

    // inject a different loop (node 2, loop 1)
    run_exp(1'b1, 2, 5, 60);
    $display("INJECT n2 : sticky=%0d(want1) footprint=%0d(want30)", sticky_diff, popcount(footprint));
    if (sticky_diff!==1'b1)  begin $display("  FAIL: sticky did not fire (n2)"); fails++; end
    if (popcount(footprint)!=30) begin $display("  FAIL: footprint not 30 (n2)"); fails++; end

    if (fails==0) $display("\nRESULT: PASS  (clean w/o injection; injection fires + stays loop-confined)");
    else          $display("\nRESULT: FAIL  (%0d checks)", fails);
    $finish;
  end
endmodule
