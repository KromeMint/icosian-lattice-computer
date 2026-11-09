// tb_ztm.sv -- GENERATED, 090517Z. EQUIVALENCE: the balanced-tree Z[phi] multiply must be
// BIT-IDENTICAL to golden_mul_cp FOR THE SAME LITERAL. A different summation ORDER is exact
// for integers, but that is a claim and it needs a test.
// ⛔ GENERATED, not typed, because my hand-written version compared a multiply by (-277,52)
//    against a reference by (1320,-935) -- a STALE literal from an earlier build -- and
//    reported 42092/42094 mismatches as a design failure. THE TB NOW CANNOT DRIFT FROM THE DUT.
// ⛔ PLANTED FAULT: ztm_bad has CA = -276 instead of -277.
`default_nettype none
module tb_ztm;
  localparam int W = 24;
  logic signed [W-1:0] x, y;
  logic signed [W-1:0] ga, gb, ta, tb, ba, bb;
  logic gov;
  golden_mul_cp #(.W(W), .CA(-277), .CB(52)) ref_m (.x(x), .y(y), .ya(ga), .yb(gb), .ovf(gov));
  ztm_0   #(.W(W)) tree_m (.x(x), .y(y), .ya(ta), .yb(tb));
  ztm_bad #(.W(W)) bad_m  (.x(x), .y(y), .ya(ba), .yb(bb));
  int nchk = 0, nbad = 0, nbadf = 0;
  task automatic one(logic signed [W-1:0] xx, logic signed [W-1:0] yy);
    x = xx; y = yy; #1;
    nchk += 2;
    if (ta !== ga) begin nbad++; if (nbad < 4) $display("  MISMATCH ya x=%0d y=%0d tree=%0d ref=%0d", xx, yy, ta, ga); end
    if (tb !== gb) begin nbad++; if (nbad < 4) $display("  MISMATCH yb x=%0d y=%0d tree=%0d ref=%0d", xx, yy, tb, gb); end
    if (ba !== ga) nbadf++;
    if (bb !== gb) nbadf++;
  endtask
  initial begin
    for (int a = -4600; a <= 4600; a += 7)
      for (int b = -4600; b <= 4600; b += 601) one(W'(a), W'(b));
    one(0,0); one(1,0); one(0,1); one(-1,-1);
    one(4592,4592); one(-4592,-4592); one(4592,-4592);
    $display("");
    $display("  literal under test     : CA=-277 CB=52");
    $display("  comparisons            : %0d", nchk);
    $display("  tree vs golden_mul_cp  : %0d mismatches", nbad);
    $display("  PLANTED FAULT (CA+1)   : %0d mismatches  (must be > 0)", nbadf);
    if (nbad == 0 && nbadf > 0)
      $display("=== PASS  bit-identical to golden_mul_cp over the operand range in use");
    else
      $display("=== FAIL  nbad=%0d nbadf=%0d", nbad, nbadf);
    $finish;
  end
endmodule
`default_nettype wire
