// native_tick.sv -- GENERATED. THE TICK, C(q) = g5 . q . g6, IN EXACT Z[phi].
//   g5 = [(0,-1), (-1,0), (1,-1), (0,0)]      g6 = [(1,0), (0,-1), (0,0), (1,-1)]
// EVERY LIMB IS IN {0, +-1}, so every golden_mul_cp folds at elaboration to ADDS -- 0 DSP, no
// constant ROM, no trig, no binary fixed-point scaling. THE TICK IS ADDS AND WIRES.
// ⛔ THIS REPLACES pair_prop.sv, WHICH USED round(cos(12 deg)*2^22) AND WAS A CONVENTIONAL
//   FIXED-POINT ROTATOR WEARING THE NAME "tick". The CO caught it before the synth returned.
// The DOWN arm is the SAME STRUCTURE WITH CONJUGATED LITERALS -- the inverse conjugate,
// measured on record as C^-1 on 120/120.
`default_nettype none
module mul_g5_l #(parameter int W=24) (
    input  var logic signed [W-1:0] xa [0:3], xb [0:3],
    output var logic signed [W-1:0] ya [0:3], yb [0:3]);
  wire signed [W-1:0] pa_0_0_0, pb_0_0_0;
  wire signed [W-1:0] pa_0_1_1, pb_0_1_1;
  wire signed [W-1:0] pa_0_2_2, pb_0_2_2;
  wire signed [W-1:0] pa_0_3_3, pb_0_3_3;
  wire signed [W-1:0] pa_1_0_1, pb_1_0_1;
  wire signed [W-1:0] pa_1_1_0, pb_1_1_0;
  wire signed [W-1:0] pa_1_2_3, pb_1_2_3;
  wire signed [W-1:0] pa_1_3_2, pb_1_3_2;
  wire signed [W-1:0] pa_2_0_2, pb_2_0_2;
  wire signed [W-1:0] pa_2_1_3, pb_2_1_3;
  wire signed [W-1:0] pa_2_2_0, pb_2_2_0;
  wire signed [W-1:0] pa_2_3_1, pb_2_3_1;
  wire signed [W-1:0] pa_3_0_3, pb_3_0_3;
  wire signed [W-1:0] pa_3_1_2, pb_3_1_2;
  wire signed [W-1:0] pa_3_2_1, pb_3_2_1;
  wire signed [W-1:0] pa_3_3_0, pb_3_3_0;
  golden_mul_cp #(.W(W), .CA(0), .CB(-1)) p_0_0_0 (.x(xa[0]), .y(xb[0]), .ya(pa_0_0_0), .yb(pb_0_0_0), .ovf());
  golden_mul_cp #(.W(W), .CA(-1), .CB(0)) p_0_1_1 (.x(xa[1]), .y(xb[1]), .ya(pa_0_1_1), .yb(pb_0_1_1), .ovf());
  golden_mul_cp #(.W(W), .CA(1), .CB(-1)) p_0_2_2 (.x(xa[2]), .y(xb[2]), .ya(pa_0_2_2), .yb(pb_0_2_2), .ovf());
  golden_mul_cp #(.W(W), .CA(0), .CB(0)) p_0_3_3 (.x(xa[3]), .y(xb[3]), .ya(pa_0_3_3), .yb(pb_0_3_3), .ovf());
  assign ya[0] = pa_0_0_0 -pa_0_1_1 -pa_0_2_2 -pa_0_3_3;
  assign yb[0] = pb_0_0_0 -pb_0_1_1 -pb_0_2_2 -pb_0_3_3;
  golden_mul_cp #(.W(W), .CA(0), .CB(-1)) p_1_0_1 (.x(xa[1]), .y(xb[1]), .ya(pa_1_0_1), .yb(pb_1_0_1), .ovf());
  golden_mul_cp #(.W(W), .CA(-1), .CB(0)) p_1_1_0 (.x(xa[0]), .y(xb[0]), .ya(pa_1_1_0), .yb(pb_1_1_0), .ovf());
  golden_mul_cp #(.W(W), .CA(1), .CB(-1)) p_1_2_3 (.x(xa[3]), .y(xb[3]), .ya(pa_1_2_3), .yb(pb_1_2_3), .ovf());
  golden_mul_cp #(.W(W), .CA(0), .CB(0)) p_1_3_2 (.x(xa[2]), .y(xb[2]), .ya(pa_1_3_2), .yb(pb_1_3_2), .ovf());
  assign ya[1] = pa_1_0_1 +pa_1_1_0 +pa_1_2_3 -pa_1_3_2;
  assign yb[1] = pb_1_0_1 +pb_1_1_0 +pb_1_2_3 -pb_1_3_2;
  golden_mul_cp #(.W(W), .CA(0), .CB(-1)) p_2_0_2 (.x(xa[2]), .y(xb[2]), .ya(pa_2_0_2), .yb(pb_2_0_2), .ovf());
  golden_mul_cp #(.W(W), .CA(-1), .CB(0)) p_2_1_3 (.x(xa[3]), .y(xb[3]), .ya(pa_2_1_3), .yb(pb_2_1_3), .ovf());
  golden_mul_cp #(.W(W), .CA(1), .CB(-1)) p_2_2_0 (.x(xa[0]), .y(xb[0]), .ya(pa_2_2_0), .yb(pb_2_2_0), .ovf());
  golden_mul_cp #(.W(W), .CA(0), .CB(0)) p_2_3_1 (.x(xa[1]), .y(xb[1]), .ya(pa_2_3_1), .yb(pb_2_3_1), .ovf());
  assign ya[2] = pa_2_0_2 -pa_2_1_3 +pa_2_2_0 +pa_2_3_1;
  assign yb[2] = pb_2_0_2 -pb_2_1_3 +pb_2_2_0 +pb_2_3_1;
  golden_mul_cp #(.W(W), .CA(0), .CB(-1)) p_3_0_3 (.x(xa[3]), .y(xb[3]), .ya(pa_3_0_3), .yb(pb_3_0_3), .ovf());
  golden_mul_cp #(.W(W), .CA(-1), .CB(0)) p_3_1_2 (.x(xa[2]), .y(xb[2]), .ya(pa_3_1_2), .yb(pb_3_1_2), .ovf());
  golden_mul_cp #(.W(W), .CA(1), .CB(-1)) p_3_2_1 (.x(xa[1]), .y(xb[1]), .ya(pa_3_2_1), .yb(pb_3_2_1), .ovf());
  golden_mul_cp #(.W(W), .CA(0), .CB(0)) p_3_3_0 (.x(xa[0]), .y(xb[0]), .ya(pa_3_3_0), .yb(pb_3_3_0), .ovf());
  assign ya[3] = pa_3_0_3 +pa_3_1_2 -pa_3_2_1 +pa_3_3_0;
  assign yb[3] = pb_3_0_3 +pb_3_1_2 -pb_3_2_1 +pb_3_3_0;
endmodule

module mul_g6_r #(parameter int W=24) (
    input  var logic signed [W-1:0] xa [0:3], xb [0:3],
    output var logic signed [W-1:0] ya [0:3], yb [0:3]);
  wire signed [W-1:0] qa_0_0_0, qb_0_0_0;
  wire signed [W-1:0] qa_0_1_1, qb_0_1_1;
  wire signed [W-1:0] qa_0_2_2, qb_0_2_2;
  wire signed [W-1:0] qa_0_3_3, qb_0_3_3;
  wire signed [W-1:0] qa_1_0_1, qb_1_0_1;
  wire signed [W-1:0] qa_1_1_0, qb_1_1_0;
  wire signed [W-1:0] qa_1_2_3, qb_1_2_3;
  wire signed [W-1:0] qa_1_3_2, qb_1_3_2;
  wire signed [W-1:0] qa_2_0_2, qb_2_0_2;
  wire signed [W-1:0] qa_2_1_3, qb_2_1_3;
  wire signed [W-1:0] qa_2_2_0, qb_2_2_0;
  wire signed [W-1:0] qa_2_3_1, qb_2_3_1;
  wire signed [W-1:0] qa_3_0_3, qb_3_0_3;
  wire signed [W-1:0] qa_3_1_2, qb_3_1_2;
  wire signed [W-1:0] qa_3_2_1, qb_3_2_1;
  wire signed [W-1:0] qa_3_3_0, qb_3_3_0;
  golden_mul_cp #(.W(W), .CA(1), .CB(0)) q_0_0_0 (.x(xa[0]), .y(xb[0]), .ya(qa_0_0_0), .yb(qb_0_0_0), .ovf());
  golden_mul_cp #(.W(W), .CA(0), .CB(-1)) q_0_1_1 (.x(xa[1]), .y(xb[1]), .ya(qa_0_1_1), .yb(qb_0_1_1), .ovf());
  golden_mul_cp #(.W(W), .CA(0), .CB(0)) q_0_2_2 (.x(xa[2]), .y(xb[2]), .ya(qa_0_2_2), .yb(qb_0_2_2), .ovf());
  golden_mul_cp #(.W(W), .CA(1), .CB(-1)) q_0_3_3 (.x(xa[3]), .y(xb[3]), .ya(qa_0_3_3), .yb(qb_0_3_3), .ovf());
  assign ya[0] = qa_0_0_0 -qa_0_1_1 -qa_0_2_2 -qa_0_3_3;
  assign yb[0] = qb_0_0_0 -qb_0_1_1 -qb_0_2_2 -qb_0_3_3;
  golden_mul_cp #(.W(W), .CA(0), .CB(-1)) q_1_0_1 (.x(xa[0]), .y(xb[0]), .ya(qa_1_0_1), .yb(qb_1_0_1), .ovf());
  golden_mul_cp #(.W(W), .CA(1), .CB(0)) q_1_1_0 (.x(xa[1]), .y(xb[1]), .ya(qa_1_1_0), .yb(qb_1_1_0), .ovf());
  golden_mul_cp #(.W(W), .CA(1), .CB(-1)) q_1_2_3 (.x(xa[2]), .y(xb[2]), .ya(qa_1_2_3), .yb(qb_1_2_3), .ovf());
  golden_mul_cp #(.W(W), .CA(0), .CB(0)) q_1_3_2 (.x(xa[3]), .y(xb[3]), .ya(qa_1_3_2), .yb(qb_1_3_2), .ovf());
  assign ya[1] = qa_1_0_1 +qa_1_1_0 +qa_1_2_3 -qa_1_3_2;
  assign yb[1] = qb_1_0_1 +qb_1_1_0 +qb_1_2_3 -qb_1_3_2;
  golden_mul_cp #(.W(W), .CA(0), .CB(0)) q_2_0_2 (.x(xa[0]), .y(xb[0]), .ya(qa_2_0_2), .yb(qb_2_0_2), .ovf());
  golden_mul_cp #(.W(W), .CA(1), .CB(-1)) q_2_1_3 (.x(xa[1]), .y(xb[1]), .ya(qa_2_1_3), .yb(qb_2_1_3), .ovf());
  golden_mul_cp #(.W(W), .CA(1), .CB(0)) q_2_2_0 (.x(xa[2]), .y(xb[2]), .ya(qa_2_2_0), .yb(qb_2_2_0), .ovf());
  golden_mul_cp #(.W(W), .CA(0), .CB(-1)) q_2_3_1 (.x(xa[3]), .y(xb[3]), .ya(qa_2_3_1), .yb(qb_2_3_1), .ovf());
  assign ya[2] = qa_2_0_2 -qa_2_1_3 +qa_2_2_0 +qa_2_3_1;
  assign yb[2] = qb_2_0_2 -qb_2_1_3 +qb_2_2_0 +qb_2_3_1;
  golden_mul_cp #(.W(W), .CA(1), .CB(-1)) q_3_0_3 (.x(xa[0]), .y(xb[0]), .ya(qa_3_0_3), .yb(qb_3_0_3), .ovf());
  golden_mul_cp #(.W(W), .CA(0), .CB(0)) q_3_1_2 (.x(xa[1]), .y(xb[1]), .ya(qa_3_1_2), .yb(qb_3_1_2), .ovf());
  golden_mul_cp #(.W(W), .CA(0), .CB(-1)) q_3_2_1 (.x(xa[2]), .y(xb[2]), .ya(qa_3_2_1), .yb(qb_3_2_1), .ovf());
  golden_mul_cp #(.W(W), .CA(1), .CB(0)) q_3_3_0 (.x(xa[3]), .y(xb[3]), .ya(qa_3_3_0), .yb(qb_3_3_0), .ovf());
  assign ya[3] = qa_3_0_3 +qa_3_1_2 -qa_3_2_1 +qa_3_3_0;
  assign yb[3] = qb_3_0_3 +qb_3_1_2 -qb_3_2_1 +qb_3_3_0;
endmodule

module mul_g5b_l #(parameter int W=24) (
    input  var logic signed [W-1:0] xa [0:3], xb [0:3],
    output var logic signed [W-1:0] ya [0:3], yb [0:3]);
  wire signed [W-1:0] ra_0_0_0, rb_0_0_0;
  wire signed [W-1:0] ra_0_1_1, rb_0_1_1;
  wire signed [W-1:0] ra_0_2_2, rb_0_2_2;
  wire signed [W-1:0] ra_0_3_3, rb_0_3_3;
  wire signed [W-1:0] ra_1_0_1, rb_1_0_1;
  wire signed [W-1:0] ra_1_1_0, rb_1_1_0;
  wire signed [W-1:0] ra_1_2_3, rb_1_2_3;
  wire signed [W-1:0] ra_1_3_2, rb_1_3_2;
  wire signed [W-1:0] ra_2_0_2, rb_2_0_2;
  wire signed [W-1:0] ra_2_1_3, rb_2_1_3;
  wire signed [W-1:0] ra_2_2_0, rb_2_2_0;
  wire signed [W-1:0] ra_2_3_1, rb_2_3_1;
  wire signed [W-1:0] ra_3_0_3, rb_3_0_3;
  wire signed [W-1:0] ra_3_1_2, rb_3_1_2;
  wire signed [W-1:0] ra_3_2_1, rb_3_2_1;
  wire signed [W-1:0] ra_3_3_0, rb_3_3_0;
  golden_mul_cp #(.W(W), .CA(0), .CB(-1)) r_0_0_0 (.x(xa[0]), .y(xb[0]), .ya(ra_0_0_0), .yb(rb_0_0_0), .ovf());
  golden_mul_cp #(.W(W), .CA(1), .CB(0)) r_0_1_1 (.x(xa[1]), .y(xb[1]), .ya(ra_0_1_1), .yb(rb_0_1_1), .ovf());
  golden_mul_cp #(.W(W), .CA(-1), .CB(1)) r_0_2_2 (.x(xa[2]), .y(xb[2]), .ya(ra_0_2_2), .yb(rb_0_2_2), .ovf());
  golden_mul_cp #(.W(W), .CA(0), .CB(0)) r_0_3_3 (.x(xa[3]), .y(xb[3]), .ya(ra_0_3_3), .yb(rb_0_3_3), .ovf());
  assign ya[0] = ra_0_0_0 -ra_0_1_1 -ra_0_2_2 -ra_0_3_3;
  assign yb[0] = rb_0_0_0 -rb_0_1_1 -rb_0_2_2 -rb_0_3_3;
  golden_mul_cp #(.W(W), .CA(0), .CB(-1)) r_1_0_1 (.x(xa[1]), .y(xb[1]), .ya(ra_1_0_1), .yb(rb_1_0_1), .ovf());
  golden_mul_cp #(.W(W), .CA(1), .CB(0)) r_1_1_0 (.x(xa[0]), .y(xb[0]), .ya(ra_1_1_0), .yb(rb_1_1_0), .ovf());
  golden_mul_cp #(.W(W), .CA(-1), .CB(1)) r_1_2_3 (.x(xa[3]), .y(xb[3]), .ya(ra_1_2_3), .yb(rb_1_2_3), .ovf());
  golden_mul_cp #(.W(W), .CA(0), .CB(0)) r_1_3_2 (.x(xa[2]), .y(xb[2]), .ya(ra_1_3_2), .yb(rb_1_3_2), .ovf());
  assign ya[1] = ra_1_0_1 +ra_1_1_0 +ra_1_2_3 -ra_1_3_2;
  assign yb[1] = rb_1_0_1 +rb_1_1_0 +rb_1_2_3 -rb_1_3_2;
  golden_mul_cp #(.W(W), .CA(0), .CB(-1)) r_2_0_2 (.x(xa[2]), .y(xb[2]), .ya(ra_2_0_2), .yb(rb_2_0_2), .ovf());
  golden_mul_cp #(.W(W), .CA(1), .CB(0)) r_2_1_3 (.x(xa[3]), .y(xb[3]), .ya(ra_2_1_3), .yb(rb_2_1_3), .ovf());
  golden_mul_cp #(.W(W), .CA(-1), .CB(1)) r_2_2_0 (.x(xa[0]), .y(xb[0]), .ya(ra_2_2_0), .yb(rb_2_2_0), .ovf());
  golden_mul_cp #(.W(W), .CA(0), .CB(0)) r_2_3_1 (.x(xa[1]), .y(xb[1]), .ya(ra_2_3_1), .yb(rb_2_3_1), .ovf());
  assign ya[2] = ra_2_0_2 -ra_2_1_3 +ra_2_2_0 +ra_2_3_1;
  assign yb[2] = rb_2_0_2 -rb_2_1_3 +rb_2_2_0 +rb_2_3_1;
  golden_mul_cp #(.W(W), .CA(0), .CB(-1)) r_3_0_3 (.x(xa[3]), .y(xb[3]), .ya(ra_3_0_3), .yb(rb_3_0_3), .ovf());
  golden_mul_cp #(.W(W), .CA(1), .CB(0)) r_3_1_2 (.x(xa[2]), .y(xb[2]), .ya(ra_3_1_2), .yb(rb_3_1_2), .ovf());
  golden_mul_cp #(.W(W), .CA(-1), .CB(1)) r_3_2_1 (.x(xa[1]), .y(xb[1]), .ya(ra_3_2_1), .yb(rb_3_2_1), .ovf());
  golden_mul_cp #(.W(W), .CA(0), .CB(0)) r_3_3_0 (.x(xa[0]), .y(xb[0]), .ya(ra_3_3_0), .yb(rb_3_3_0), .ovf());
  assign ya[3] = ra_3_0_3 +ra_3_1_2 -ra_3_2_1 +ra_3_3_0;
  assign yb[3] = rb_3_0_3 +rb_3_1_2 -rb_3_2_1 +rb_3_3_0;
endmodule

module mul_g6b_r #(parameter int W=24) (
    input  var logic signed [W-1:0] xa [0:3], xb [0:3],
    output var logic signed [W-1:0] ya [0:3], yb [0:3]);
  wire signed [W-1:0] sa_0_0_0, sb_0_0_0;
  wire signed [W-1:0] sa_0_1_1, sb_0_1_1;
  wire signed [W-1:0] sa_0_2_2, sb_0_2_2;
  wire signed [W-1:0] sa_0_3_3, sb_0_3_3;
  wire signed [W-1:0] sa_1_0_1, sb_1_0_1;
  wire signed [W-1:0] sa_1_1_0, sb_1_1_0;
  wire signed [W-1:0] sa_1_2_3, sb_1_2_3;
  wire signed [W-1:0] sa_1_3_2, sb_1_3_2;
  wire signed [W-1:0] sa_2_0_2, sb_2_0_2;
  wire signed [W-1:0] sa_2_1_3, sb_2_1_3;
  wire signed [W-1:0] sa_2_2_0, sb_2_2_0;
  wire signed [W-1:0] sa_2_3_1, sb_2_3_1;
  wire signed [W-1:0] sa_3_0_3, sb_3_0_3;
  wire signed [W-1:0] sa_3_1_2, sb_3_1_2;
  wire signed [W-1:0] sa_3_2_1, sb_3_2_1;
  wire signed [W-1:0] sa_3_3_0, sb_3_3_0;
  golden_mul_cp #(.W(W), .CA(1), .CB(0)) s_0_0_0 (.x(xa[0]), .y(xb[0]), .ya(sa_0_0_0), .yb(sb_0_0_0), .ovf());
  golden_mul_cp #(.W(W), .CA(0), .CB(1)) s_0_1_1 (.x(xa[1]), .y(xb[1]), .ya(sa_0_1_1), .yb(sb_0_1_1), .ovf());
  golden_mul_cp #(.W(W), .CA(0), .CB(0)) s_0_2_2 (.x(xa[2]), .y(xb[2]), .ya(sa_0_2_2), .yb(sb_0_2_2), .ovf());
  golden_mul_cp #(.W(W), .CA(-1), .CB(1)) s_0_3_3 (.x(xa[3]), .y(xb[3]), .ya(sa_0_3_3), .yb(sb_0_3_3), .ovf());
  assign ya[0] = sa_0_0_0 -sa_0_1_1 -sa_0_2_2 -sa_0_3_3;
  assign yb[0] = sb_0_0_0 -sb_0_1_1 -sb_0_2_2 -sb_0_3_3;
  golden_mul_cp #(.W(W), .CA(0), .CB(1)) s_1_0_1 (.x(xa[0]), .y(xb[0]), .ya(sa_1_0_1), .yb(sb_1_0_1), .ovf());
  golden_mul_cp #(.W(W), .CA(1), .CB(0)) s_1_1_0 (.x(xa[1]), .y(xb[1]), .ya(sa_1_1_0), .yb(sb_1_1_0), .ovf());
  golden_mul_cp #(.W(W), .CA(-1), .CB(1)) s_1_2_3 (.x(xa[2]), .y(xb[2]), .ya(sa_1_2_3), .yb(sb_1_2_3), .ovf());
  golden_mul_cp #(.W(W), .CA(0), .CB(0)) s_1_3_2 (.x(xa[3]), .y(xb[3]), .ya(sa_1_3_2), .yb(sb_1_3_2), .ovf());
  assign ya[1] = sa_1_0_1 +sa_1_1_0 +sa_1_2_3 -sa_1_3_2;
  assign yb[1] = sb_1_0_1 +sb_1_1_0 +sb_1_2_3 -sb_1_3_2;
  golden_mul_cp #(.W(W), .CA(0), .CB(0)) s_2_0_2 (.x(xa[0]), .y(xb[0]), .ya(sa_2_0_2), .yb(sb_2_0_2), .ovf());
  golden_mul_cp #(.W(W), .CA(-1), .CB(1)) s_2_1_3 (.x(xa[1]), .y(xb[1]), .ya(sa_2_1_3), .yb(sb_2_1_3), .ovf());
  golden_mul_cp #(.W(W), .CA(1), .CB(0)) s_2_2_0 (.x(xa[2]), .y(xb[2]), .ya(sa_2_2_0), .yb(sb_2_2_0), .ovf());
  golden_mul_cp #(.W(W), .CA(0), .CB(1)) s_2_3_1 (.x(xa[3]), .y(xb[3]), .ya(sa_2_3_1), .yb(sb_2_3_1), .ovf());
  assign ya[2] = sa_2_0_2 -sa_2_1_3 +sa_2_2_0 +sa_2_3_1;
  assign yb[2] = sb_2_0_2 -sb_2_1_3 +sb_2_2_0 +sb_2_3_1;
  golden_mul_cp #(.W(W), .CA(-1), .CB(1)) s_3_0_3 (.x(xa[0]), .y(xb[0]), .ya(sa_3_0_3), .yb(sb_3_0_3), .ovf());
  golden_mul_cp #(.W(W), .CA(0), .CB(0)) s_3_1_2 (.x(xa[1]), .y(xb[1]), .ya(sa_3_1_2), .yb(sb_3_1_2), .ovf());
  golden_mul_cp #(.W(W), .CA(0), .CB(1)) s_3_2_1 (.x(xa[2]), .y(xb[2]), .ya(sa_3_2_1), .yb(sb_3_2_1), .ovf());
  golden_mul_cp #(.W(W), .CA(1), .CB(0)) s_3_3_0 (.x(xa[3]), .y(xb[3]), .ya(sa_3_3_0), .yb(sb_3_3_0), .ovf());
  assign ya[3] = sa_3_0_3 +sa_3_1_2 -sa_3_2_1 +sa_3_3_0;
  assign yb[3] = sb_3_0_3 +sb_3_1_2 -sb_3_2_1 +sb_3_3_0;
endmodule

// ⛔⛔⛔ THE RENORMALISATION. MEASURED 120/120 ON HIS CODEBOOK: |g5| = |g6| = 2, so the tick
//   scales the norm by 4; EVERY output limb is divisible by 4, and (tick >> 2) reproduces the
//   codebook's next node EXACTLY on all 120 nodes.
//   ⇒ WITHOUT THIS SHIFT THE LIMBS DOUBLE EVERY TICK and a W=24 datapath OVERFLOWS IN 12
//     TICKS -- less than half a revolution. That is what M36 retracted.
//   ⇒ WITH IT THE LIMBS NEVER GROW. They stay at the codebook maximum of 2 BITS.
module native_tick #(parameter int W=24, parameter bit INV=0) (
    input  var logic signed [W-1:0] xa [0:3], xb [0:3],
    output var logic signed [W-1:0] ya [0:3], yb [0:3]);
  wire signed [W-1:0] ma [0:3], mb [0:3];
  wire signed [W-1:0] ra [0:3], rb [0:3];
  generate
    if (INV == 0) begin : fwd
      mul_g5_l  #(.W(W)) u1 (.xa(xa), .xb(xb), .ya(ma), .yb(mb));
      mul_g6_r  #(.W(W)) u2 (.xa(ma), .xb(mb), .ya(ra), .yb(rb));
    end else begin : inv
      mul_g5b_l #(.W(W)) u1 (.xa(xa), .xb(xb), .ya(ma), .yb(mb));
      mul_g6b_r #(.W(W)) u2 (.xa(ma), .xb(mb), .ya(ra), .yb(rb));
    end
  endgenerate
  // the exact renormalisation: >>> 2. WIRES, not logic. Measured exact 120/120.
  genvar nk;
  generate for (nk=0; nk<4; nk++) begin : rn
    assign ya[nk] = ra[nk] >>> 2;
    assign yb[nk] = rb[nk] >>> 2;
  end endgenerate
endmodule
`default_nettype wire
