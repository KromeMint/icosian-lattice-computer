// detect_sent2 -- the same detector with NO reference arms. The injected
// value is a SENTINEL outside the 0..119 label range, so "where is the
// perturbation" is "which slot holds the sentinel" -- a compare against a
// CONSTANT. Two 840-bit states in instead of four.
// Built to MEASURE the saving I claimed, rather than assert it twice.
module detect_sent2 #(parameter int NB = 7, parameter int N = 120,
                      parameter logic [NB-1:0] SENT = 7'd127) (
    input  logic [N*NB-1:0] pf, pb,
    output logic            coincide
);
    logic [N-1:0] f, g;
    always_comb
        for (int k = 0; k < N; k++) begin
            f[k] = (pf[k*NB +: NB] == SENT);
            g[k] = (pb[k*NB +: NB] == SENT);
        end
    assign coincide = |(f & g);
endmodule
