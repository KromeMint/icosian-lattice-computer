// detect_ref4 -- coincidence detector AS I BUILT IT: each probe arm
// differenced against its own CLEAN REFERENCE arm. Four 840-bit states in.
// This is the version whose cost I quoted as "a 7-bit equality comparator".
module detect_ref4 #(parameter int NB = 7, parameter int N = 120) (
    input  logic [N*NB-1:0] cf, pf, cb, pb,
    output logic            coincide
);
    logic [N-1:0] f, g;
    always_comb
        for (int k = 0; k < N; k++) begin
            f[k] = (cf[k*NB +: NB] != pf[k*NB +: NB]);
            g[k] = (cb[k*NB +: NB] != pb[k*NB +: NB]);
        end
    assign coincide = |(f & g);
endmodule
