// GENERATED. ORACLE = Fibonacci: phi^k has limbs (F(k-1), F(k)) EXACTLY,
// so stepping the ladder from phi^0 must reproduce the Fibonacci pairs.
localparam int NSTEP = 31;
localparam logic signed [19:0] PA [0:31] = '{20'sd1,20'sd0,20'sd1,20'sd1,20'sd2,20'sd3,20'sd5,20'sd8,20'sd13,20'sd21,20'sd34,20'sd55,20'sd89,20'sd144,20'sd233,20'sd377,20'sd610,20'sd987,20'sd1597,20'sd2584,20'sd4181,20'sd6765,20'sd10946,20'sd17711,20'sd28657,20'sd46368,20'sd75025,20'sd121393,20'sd196418,20'sd317811,20'sd514229,20'sd832040};
localparam logic signed [19:0] PB [0:31] = '{20'sd0,20'sd1,20'sd1,20'sd2,20'sd3,20'sd5,20'sd8,20'sd13,20'sd21,20'sd34,20'sd55,20'sd89,20'sd144,20'sd233,20'sd377,20'sd610,20'sd987,20'sd1597,20'sd2584,20'sd4181,20'sd6765,20'sd10946,20'sd17711,20'sd28657,20'sd46368,20'sd75025,20'sd121393,20'sd196418,20'sd317811,20'sd514229,20'sd832040,20'sd1346269};
