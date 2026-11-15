`timescale 1ns/1ps
// Validate enumeration-through-the-dynamic-memory: the DRAINED (recalled) survivor stream must reproduce the
// GENERATED survivor set exactly (count_out==count_ref, chk_out==chk_ref), with drops==0 and max_occ<DEPTH.
// Two windows share DEPTH=93/RECALL_LAG=30 -> if max_occ and max_lat are the SAME at both sizes, occupancy is
// window-INDEPENDENT: the "no wall" claim (enumeration rides the memory at compute cadence, bounded at all scales).
module tb_sieve_enum_big;
    logic clk=0; always #5 clk=~clk;
    logic rst, go;

    // window A: [2,8642) -> 1664 / 0x086f ;  window B: [2,30002) -> 5761 / 0x004046
    logic [23:0] a_cref,a_chr,a_cout,a_cho,a_drop,a_lat; logic [15:0] a_occ; logic a_done;
    logic [23:0] b_cref,b_chr,b_cout,b_cho,b_drop,b_lat; logic [15:0] b_occ; logic b_done;
    sieve_enum_core #(.N0(2),.NMAX(8642), .DEPTH(93),.RECALL_LAG(30)) A
        (.clk,.rst,.go,.count_ref(a_cref),.chk_ref(a_chr),.count_out(a_cout),.chk_out(a_cho),
         .drops(a_drop),.max_occ(a_occ),.max_lat(a_lat),.done(a_done));
    sieve_enum_core #(.N0(2),.NMAX(300002),.DEPTH(93),.RECALL_LAG(30)) B
        (.clk,.rst,.go,.count_ref(b_cref),.chk_ref(b_chr),.count_out(b_cout),.chk_out(b_cho),
         .drops(b_drop),.max_occ(b_occ),.max_lat(b_lat),.done(b_done));

    function automatic void report(string tag, int exp_c, int exp_k,
        logic [23:0] cref, logic [23:0] chr, logic [23:0] cout, logic [23:0] cho,
        logic [23:0] drop, logic [15:0] occ, logic [23:0] lat, output bit ok);
        bit gen_ok  = (cref==exp_c) && (chr==exp_k);
        bit loss_ok = (cout==cref)  && (cho==chr) && (drop==0);
        ok = gen_ok && loss_ok && (occ < 93);
        $display("%s  gen: count=%0d chk=0x%06h (exp %0d/0x%06h)  | enum(drained): count=%0d chk=0x%06h  drops=%0d  max_occ=%0d/93  max_lat=%0d ticks  -> %s",
                 tag, cref,chr,exp_c,exp_k, cout,cho, drop, occ, lat, ok?"PASS":"FAIL");
    endfunction

    bit okA, okB;
    initial begin
        rst=1; go=0; repeat(3) @(negedge clk);
        rst=0; @(negedge clk); go=1;
        wait(a_done && b_done); repeat(2) @(negedge clk); #1;
        report("[2, 8642) ", 1664, 24'h00086f, a_cref,a_chr,a_cout,a_cho,a_drop,a_occ,a_lat, okA);
        report("[2,30002) ", 5761, 24'h004046, b_cref,b_chr,b_cout,b_cho,b_drop,b_occ,b_lat, okB);
        $display("WINDOW-INDEPENDENCE: max_occ %0d vs %0d, max_lat %0d vs %0d  -> %s",
                 a_occ,b_occ,a_lat,b_lat, (a_occ==b_occ && a_lat==b_lat)?"BOUNDED (no wall)":"grows with window");
        $display("ENUMERATION-VIA-MEMORY %s", (okA&&okB)?"PASS":"FAIL");
        $finish;
    end
endmodule
