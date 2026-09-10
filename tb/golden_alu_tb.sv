// ALU + one-node arithmetic tick.
// Oracle: Lattice_Machine_emulator.py gmul/gadd; ALU note Hurwitz walk;
// C^n from exact Z[phi] against geometry g5/g6.
module golden_alu_tb;
    localparam int W = 32;

    // ---- primitives ----
    logic signed [W-1:0] a,b,c,d, ya,yb, aa,ab;
    logic ovf_add, ovf_mul;
    golden_add #(.W(W)) u_add(.a(a),.b(b),.c(c),.d(d),.ya(aa),.yb(ab),.ovf(ovf_add));
    golden_mul #(.W(W)) u_mul(.a(a),.b(b),.c(c),.d(d),.ya(ya),.yb(yb),.ovf(ovf_mul));

    integer fails, passes;

    // ---- qmul / tick ----
    logic signed [8*W-1:0] p, q, r, qn;
    logic signed [W-1:0]   sp, sq, sr, sn;
    logic ovf_q, ovf_t;
    golden_qmul #(.W(W)) u_qmul(.p(p),.sp(sp),.q(q),.sq(sq),.r(r),.sr(sr),.ovf(ovf_q));
    golden_tick #(.W(W)) u_tick(.q_in(p),.s_in(sp),.q_out(qn),.s_out(sn),.ovf(ovf_t));

    function automatic signed [8*W-1:0] pack4;
        input integer wa,wb,xa,xb,ya_,yb_,za,zb;
        begin
            pack4 = '0;
            pack4[0*W+:W]=wa; pack4[1*W+:W]=wb;
            pack4[2*W+:W]=xa; pack4[3*W+:W]=xb;
            pack4[4*W+:W]=ya_; pack4[5*W+:W]=yb_;
            pack4[6*W+:W]=za; pack4[7*W+:W]=zb;
        end
    endfunction

    task automatic expect_pair;
        input string tag;
        input integer ga, gb;
        begin
            #1;
            if ($signed(ya) != ga || $signed(yb) != gb) begin
                $display("FAIL %s got (%0d,%0d) want (%0d,%0d)", tag,
                         $signed(ya),$signed(yb),ga,gb);
                fails = fails + 1;
            end else passes = passes + 1;
        end
    endtask

    task automatic expect_q;
        input string tag;
        input signed [8*W-1:0] bus;
        input integer wa,wb,xa,xb,ya_,yb_,za,zb;
        begin
            if ($signed(bus[0*W+:W])!=wa || $signed(bus[1*W+:W])!=wb ||
                $signed(bus[2*W+:W])!=xa || $signed(bus[3*W+:W])!=xb ||
                $signed(bus[4*W+:W])!=ya_|| $signed(bus[5*W+:W])!=yb_||
                $signed(bus[6*W+:W])!=za || $signed(bus[7*W+:W])!=zb) begin
                $display("FAIL %s got (%0d,%0d)(%0d,%0d)(%0d,%0d)(%0d,%0d)",
                    tag,
                    $signed(bus[0*W+:W]),$signed(bus[1*W+:W]),
                    $signed(bus[2*W+:W]),$signed(bus[3*W+:W]),
                    $signed(bus[4*W+:W]),$signed(bus[5*W+:W]),
                    $signed(bus[6*W+:W]),$signed(bus[7*W+:W]));
                $display("         want (%0d,%0d)(%0d,%0d)(%0d,%0d)(%0d,%0d)",
                    wa,wb,xa,xb,ya_,yb_,za,zb);
                fails = fails + 1;
            end else passes = passes + 1;
        end
    endtask

    integer n;
    logic signed [8*W-1:0] acc;
    logic signed [W-1:0]   accs;

    initial begin
        fails = 0; passes = 0;
        a=0;b=0;c=0;d=0; p='0;q='0; sp=0; sq=0;

        // 1. phi * phi = (1,1)
        a=0; b=1; c=0; d=1;
        expect_pair("phi^2", 1, 1);

        // 2. (3,5)*(0,1) = (5,8)   phi^5 * phi = phi^6
        a=3; b=5; c=0; d=1;
        expect_pair("phi^6", 5, 8);

        // 3. Hurwitz g6 walk from I. ALU note §5.
        acc  = pack4(1,0, 0,0, 0,0, 0,0);
        accs = 0;
        q    = pack4(1,0, -1,0, -1,0, -1,0);
        sq   = 1;
        begin
            integer hwa[1:6], hwb[1:6], hxa[1:6], hya[1:6], hza[1:6];
            // from exact python: all b-lanes 0
            // n=1 (1,-1,-1,-1)
            // n=2 (-2,-2,-2,-2)
            // n=3 (-8,0,0,0)
            // n=4 (-8,8,8,8)
            // n=5 (16,16,16,16)
            // n=6 (64,0,0,0)
            hwa[1]=1;  hxa[1]=-1; hya[1]=-1; hza[1]=-1;
            hwa[2]=-2; hxa[2]=-2; hya[2]=-2; hza[2]=-2;
            hwa[3]=-8; hxa[3]=0;  hya[3]=0;  hza[3]=0;
            hwa[4]=-8; hxa[4]=8;  hya[4]=8;  hza[4]=8;
            hwa[5]=16; hxa[5]=16; hya[5]=16; hza[5]=16;
            hwa[6]=64; hxa[6]=0;  hya[6]=0;  hza[6]=0;
            for (n = 1; n <= 6; n = n + 1) begin
                p = acc; sp = accs;
                #1;
                expect_q("Hg6", r, hwa[n],0, hxa[n],0, hya[n],0, hza[n],0);
                if (sr != n) begin
                    $display("FAIL Hg6 s got %0d want %0d", sr, n);
                    fails = fails + 1;
                end else passes = passes + 1;
                acc = r; accs = sr;
            end
        end

        // 4. First carrier tick C(I)
        p  = pack4(1,0, 0,0, 0,0, 0,0);
        sp = 0;
        #1;
        expect_q("C1", qn, 0,-1, 1,0, 1,-1, 0,0);
        if (sn != 1) begin
            $display("FAIL C1 s got %0d want 1", sn);
            fails = fails + 1;
        end else passes = passes + 1;

        // 5. Walk C^n(I) to n=15. Tick now normalizes: C^15 = -I, s=0.
        acc = pack4(1,0, 0,0, 0,0, 0,0);
        accs = 0;
        for (n = 1; n <= 15; n = n + 1) begin
            p = acc; sp = accs;
            #1;
            acc = qn; accs = sn;
        end
        expect_q("C15", acc, -1,0, 0,0, 0,0, 0,0);
        if (accs != 0) begin
            $display("FAIL C15 s got %0d want 0", accs);
            fails = fails + 1;
        end else passes = passes + 1;

        if (fails != 0) begin
            $display("ALU/TICK: FAIL fails=%0d passes=%0d", fails, passes);
            $fatal(1);
        end
        $display("GOLDEN ALU + TICK: W=%0d  passes=%0d", W, passes);
        $display("  phi^2, phi^6");
        $display("  Hurwitz g6^6 = 64 I (ALU note)");
        $display("  C(I) normalized; C^15(I)=-I s=0  (geometry g5/g6)");
        $finish;
    end
endmodule
