`timescale 1ns/1ps
// M2 -- integrity-mode sieve. Two mirrored planes (UP + antipodal DOWN) run the SAME sieve; the fold-parity
// invariant is up-cell == down-cell for every candidate (op_FOLD "compare against the mirror"). A single-cell
// fault on the DOWN plane breaks it -> detected. Reuses sieve_top (no new DUT logic); NCAND=120, [2,122).
module tb_sieve_integrity;
    localparam int NCAND=120, N0=2;
    logic clk=0; always #5 clk=~clk;
    logic rst, tick, sieve; logic [6:0] seed_addr, raddr;
    logic [4:0] seed_phi; logic [2:0] seed_c7; logic [3:0] seed_c11, seed_c13; logic [12:0] seed_n;
    logic u_se, d_se; logic [4:0] u_phi, d_phi; logic u_mark, d_mark;

    sieve_top #(.NCAND(NCAND)) up (.clk,.rst,.tick,.sieve,.seed_en(u_se),.seed_addr,.seed_phi,.seed_c7,
                                   .seed_c11,.seed_c13,.seed_n,.raddr,.phi_o(u_phi),.mark_o(u_mark));
    sieve_top #(.NCAND(NCAND)) dn (.clk,.rst,.tick,.sieve,.seed_en(d_se),.seed_addr,.seed_phi,.seed_c7,
                                   .seed_c11,.seed_c13,.seed_n,.raddr,.phi_o(d_phi),.mark_o(d_mark));

    integer g, n, viol0, viol1;
    initial begin
        rst=1; tick=0; sieve=0; u_se=0; d_se=0; seed_addr=0; raddr=0;
        seed_phi=0; seed_c7=0; seed_c11=0; seed_c13=0; seed_n=0;
        @(negedge clk); @(negedge clk); rst=0;

        // seed BOTH planes identically (the antipodal mirror holds the same candidate)
        for (g=0; g<NCAND; g=g+1) begin
            n=N0+g; @(negedge clk); u_se=1; d_se=1;
            seed_addr=g[6:0]; seed_phi=(n%30); seed_c7=(n%7); seed_c11=(n%11); seed_c13=(n%13); seed_n=n[12:0];
        end
        @(negedge clk); u_se=0; d_se=0;

        // sieve both
        @(negedge clk); sieve=1; @(negedge clk); sieve=0;

        // fold-parity BEFORE fault: up == down everywhere
        viol0=0;
        for (g=0; g<NCAND; g=g+1) begin @(negedge clk); raddr=g[6:0]; #1;
            if (u_phi!==d_phi || u_mark!==d_mark) viol0=viol0+1; end
        $display("M2 FOLD-PARITY (pre-fault): up==down violations = %0d -> %s", viol0, (viol0==0)?"mirror holds":"FAIL");

        // inject a single-cell fault on the DOWN plane: re-seed cell 50 with a corrupted phase
        @(negedge clk); d_se=1; u_se=0; seed_addr=7'd50; seed_phi=5'd17; seed_n=(N0+50);
        @(negedge clk); d_se=0;

        // fold-parity AFTER fault: invariant must trip
        viol1=0;
        for (g=0; g<NCAND; g=g+1) begin @(negedge clk); raddr=g[6:0]; #1;
            if (u_phi!==d_phi || u_mark!==d_mark) viol1=viol1+1; end
        $display("M2 FOLD-PARITY (post single-cell fault on down cell 50): violations = %0d -> %s",
                 viol1, (viol1>0)?"DETECTED":"missed");

        $display("VERDICT: %s -- integrity-mode sieve: mirrored planes, fold-parity holds clean and catches a single-cell fault.",
                 (viol0==0 && viol1>0)?"PASS":"FAIL");
        $finish;
    end
endmodule
