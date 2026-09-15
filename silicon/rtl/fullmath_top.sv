`timescale 1ns/1ps
// COMBINED sim build "with the math in it": the golden-ALU register CPU (exact ℤ[φ] math ISA) + the
// programmable sieve + two-engine (L+R) + enum memory (depth 32) + tick-hash fingerprint + divider-free MR
// + the 10^6 deepwheel finder, all on one fabric. Driven by a free counter; every output XOR-reduced into a
// port so nothing is optimized away. OOC synth => the measured combined utilization table.
module fullmath_top (input logic clk, input logic rst, output logic [63:0] probe);
    logic [31:0] t;
    always_ff @(posedge clk) if (rst) t<=32'd0; else t<=t+32'd1;
    wire go = t[3], start = t[4], run = t[5];

    // --- the math: golden-ALU register CPU (exact ℤ[φ]) ---
    wire [7:0] pc; wire halted, zflag, sflag; wire signed [31:0] r_a, r_b;
    golden_reg_cpu #(.W(32),.IW(32),.PA(8)) u_cpu (.clk,.rst,.run(run),
        .prog_we(t[2]), .prog_addr(t[7:0]), .prog_wdata(t),
        .pc(pc), .halted(halted), .zflag(zflag), .sflag_neg(sflag),
        .r_out_a(r_a), .r_out_b(r_b), .out_sel(t[4:0]));

    // --- programmable sieve ---
    wire [23:0] s_cnt,s_chk,s_tk; wire s_done;
    sieve_recur_prog_core u_sv (.clk,.rst,.go(go),.nmax(24'd8642),.count(s_cnt),.chk(s_chk),.ticks(s_tk),.done(s_done));

    // --- two-engine (left + chiral-right) ---
    wire [13:0] l_c,r_c; wire [15:0] l_k,r_k; wire l_d,r_d;
    sieve_twoengine_core #(.ENGINE(0)) u_L (.clk,.rst,.go(go),.count(l_c),.chk(l_k),.done(l_d));
    sieve_twoengine_core #(.ENGINE(1)) u_R (.clk,.rst,.go(go),.count(r_c),.chk(r_k),.done(r_d));

    // --- enum memory (radial shells, depth 32) ---
    wire [23:0] e_cr,e_kr,e_co,e_ko,e_dr,e_lat; wire [15:0] e_occ; wire e_done;
    sieve_enum_core #(.DEPTH(32)) u_en (.clk,.rst,.go(go),
        .count_ref(e_cr),.chk_ref(e_kr),.count_out(e_co),.chk_out(e_ko),
        .drops(e_dr),.max_occ(e_occ),.max_lat(e_lat),.done(e_done));

    // --- tick-hash fingerprint ---
    wire h_v; wire [63:0] h_out;
    tick_hash_core u_th (.clk,.rst,.start(start),.in_valid(t[0]),.in_last(t[1]),.in_word({t,t}),.out_valid(h_v),.out_hash(h_out));

    // --- divider-free Miller-Rabin ---
    wire mr_busy,mr_done,mr_prime;
    mr_iter_unit u_mr (.clk,.rst,.start(start),.n(t),.busy(mr_busy),.done(mr_done),.is_prime(mr_prime));

    // --- deepwheel 10^6 finder ---
    wire [23:0] dw_c,dw_k; wire dw_d;
    sieve_dw6 u_dw (.clk,.rst,.go(go),.count(dw_c),.chk(dw_k),.done(dw_d));

    always_ff @(posedge clk) if (rst) probe<=64'd0; else probe <=
        {pc,halted,zflag,sflag} ^ {r_a,r_b} ^ {s_cnt,s_chk,s_tk} ^ {l_c,r_c,l_k,r_k}
        ^ {e_co,e_ko,e_occ,e_dr[7:0]} ^ h_out ^ {mr_busy,mr_done,mr_prime} ^ {dw_c,dw_k}
        ^ {s_done,l_d,r_d,e_done,dw_d,halted};
endmodule
