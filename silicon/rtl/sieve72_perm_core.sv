`timescale 1ns/1ps
// sieve72 PERMUTATION readout: no arithmetic, no linear algebra. The survivor pattern is read out by the TICK
// itself -- a shift/rotation -- in parallel across the NP plates. NO adder-tree popcount (arithmetic) and NO
// XOR-tree checksum (linear algebra); those were the mistranslation that ballooned area. The 1-cycle wheel-30
// strike already computed the survivor mask; here each plate's own cell FFs form a 120-stage shift chain and
// the mask is permuted past one output port per plate. NP survivor bits per cycle, PLATE cycles to drain.
// Any scalar "count" is a CONSUMER-side act, not the machine's verb.
module sieve72_perm_core #(parameter int N=8640, parameter int PLATE=120) (
    input  logic clk, rst, go,
    input  logic [7:0] seedrom [0:N-1],
    output logic [N/PLATE-1:0] surv,      // one survivor bit per plate, this stream position
    output logic valid,                   // survivor bit valid (during the drain)
    output logic done
);
    localparam int NP = N/PLATE;
    logic [4:0] phi  [0:N-1];
    logic [2:0] ex   [0:N-1];
    logic       mark [0:N-1];             // 1 = struck (composite); doubles as the shift chain during drain
    typedef enum logic [1:0] {S_WAIT, S_SIEVE, S_STREAM, S_DONE} st_t;
    st_t st;
    wire sieve  = (st==S_SIEVE);
    wire stream = (st==S_STREAM);

    logic loaded = 1'b0, load = 1'b0;
    always_ff @(posedge clk) begin
        if (rst)          begin loaded<=1'b0; load<=1'b1; end
        else if (!loaded) begin load<=1'b1; loaded<=1'b1; end
        else               load<=1'b0;
    end

    genvar g;
    generate for (g=0; g<N; g=g+1) begin : cel
        localparam int POS = g % PLATE;                 // position within the plate (0 = output head)
        wire [7:0] rw = seedrom[g];
        wire strike = ((phi[g]%5'd2==0) & ~ex[g][0])
                    | ((phi[g]%5'd3==0) & ~ex[g][1])
                    | ((phi[g]%5'd5==0) & ~ex[g][2]);
        always_ff @(posedge clk) begin
            if (rst || load) begin phi[g] <= rw[4:0]; ex[g] <= rw[7:5]; mark[g] <= 1'b0; end
            else if (sieve)  mark[g] <= mark[g] | strike;
            else if (stream) mark[g] <= (POS==PLATE-1) ? 1'b1 : mark[g+1];   // TICK: shift toward the head
        end
    end endgenerate

    // parallel permutation output: head cell of each plate, survivor = ~mark
    genvar p;
    generate for (p=0; p<NP; p=p+1) begin : port
        assign surv[p] = ~mark[p*PLATE];
    end endgenerate

    logic [$clog2(PLATE)-1:0] t;                         // drain position counter (a phase, not arithmetic on data)
    always_ff @(posedge clk) begin
        if (rst) begin st<=S_WAIT; t<=0; valid<=1'b0; done<=1'b0; end
        else case (st)
            S_WAIT:   begin valid<=1'b0; done<=1'b0; if (go) begin st<=S_SIEVE; t<=0; end end
            S_SIEVE:  begin st<=S_STREAM; t<=0; valid<=1'b1; end   // marks latch here; first bits valid next edge
            S_STREAM: begin
                if (t == PLATE-1) begin st<=S_DONE; valid<=1'b0; done<=1'b1; end
                else t <= t + 1'b1;
            end
            S_DONE:   done<=1'b1;
            default:  st<=S_WAIT;
        endcase
    end
endmodule
