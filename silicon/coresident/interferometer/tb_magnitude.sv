`timescale 1ns/1ps
// Sweep the magnitude_cpu: dial lag k, feed (i, C^k(i)) for all 120 nodes, tabulate the Born-magnitude
// codes and the self-certs. k=0 must give magnitude 1 on every node (norm = 1). Each k reports a
// distribution over the golden magnitude alphabet {0, 1/(4phi^2), 1/4, phi^2/4, 1}. in_alph must stay 1.
module tb_magnitude;
    logic [6:0] ni, nj;
    logic signed [31:0] da, db;
    logic [2:0] mag; logic in_alph;
    magnitude_cpu #(.W(32)) dut (.ni(ni), .nj(nj), .dot_a(da), .dot_b(db), .mag(mag), .in_alph(in_alph));

    integer tick [0:119];                    // C : tick[m] = C(m)  (from rom_tick.hex)
    integer romtmp [0:119];
    integer k, i, x, s, cnt [0:7]; integer sticky; integer normfail;

    initial begin
        $readmemh("rom_tick.hex", romtmp);
        for (i=0;i<120;i=i+1) tick[i]=romtmp[i];
        sticky=0;
        $display("lag |  mag0(0)  mag1(1/4phi^2)  mag2(1/4)  mag3(phi^2/4)  mag4(1) | in_alph");
        for (k=0;k<16;k=k+1) begin
            for (s=0;s<8;s=s+1) cnt[s]=0;
            for (i=0;i<120;i=i+1) begin
                x=i;
                for (s=0;s<k;s=s+1) x=tick[x];      // x = C^k(i)
                ni=i[6:0]; nj=x[6:0]; #1;
                cnt[mag]=cnt[mag]+1;
                if (!in_alph) sticky=sticky+1;
            end
            $display("%3d |   %4d       %4d        %4d       %4d      %4d   |   %s",
                     k, cnt[0], cnt[1], cnt[2], cnt[3], cnt[4], (sticky==0)?"OK":"FAIL");
        end
        // norm self-cert: k=0 -> every node overlaps itself at magnitude 1
        normfail=0; ni=0; nj=0; #1;
        for (i=0;i<120;i=i+1) begin ni=i[6:0]; nj=i[6:0]; #1; if (mag!=3'd4) normfail=normfail+1; end
        $display("NORM self-cert (k=0, <U_i,U_i>=1 -> mag 1 on all 120): %s (%0d fails)",
                 (normfail==0)?"PASS":"FAIL", normfail);
        $display("ALPHABET self-cert over full sweep: %s (%0d out-of-alphabet)",
                 (sticky==0)?"PASS":"FAIL", sticky);
        $finish;
    end
endmodule
