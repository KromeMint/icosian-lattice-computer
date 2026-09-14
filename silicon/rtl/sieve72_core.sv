`timescale 1ns/1ps
// sieve72 CORE (synthesis + sim shared): lean wheel-30 cells + SEQUENTIAL reduction.
// FIX: the old reduction was a single-cycle combinational serial-accumulate over all N=8640 cells
// (cnt_c = cnt_c + 1 in an always_comb loop) -> an 8640-deep ripple-add cone that detonated Cross-Boundary
// & Area Optimization (the 9h stall) and could never close timing. Here the reduction is SEQUENTIAL: one
// cell per cycle, register-accumulated -> no wide combinational cone, trivially timing-clean.
// Cell logic (self-seed + wheel-30 strike + reversible mark) is unchanged from the verified M1.
module sieve72_core #(parameter int N=8640) (
    input  logic clk, rst, go,                 // pulse go=1 to start (seed already loaded on rst)
    input  logic [7:0] seedrom [0:N-1],        // per-cell {ex[7:5], phi[4:0]}
    output logic [13:0] count, output logic [15:0] chk, output logic done
);
    logic [4:0] phi  [0:N-1];
    logic [2:0] ex   [0:N-1];
    logic       mark [0:N-1];
    typedef enum logic [1:0] {S_WAIT, S_SIEVE, S_COUNT, S_DONE} st_t;
    st_t st;
    wire sieve = (st==S_SIEVE);

    // self-triggered power-up seed load: `loaded` powers up to 0, so `load` pulses on the first clock(s)
    // after config REGARDLESS of the external reset (which does not pulse post-program on this board).
    logic loaded = 1'b0;
    logic load   = 1'b0;
    always_ff @(posedge clk) begin
        if (rst)          begin loaded <= 1'b0; load <= 1'b1; end   // reset re-arms the load too
        else if (!loaded) begin load <= 1'b1; loaded <= 1'b1; end   // one-shot at power-up
        else               load <= 1'b0;
    end

    genvar g;
    generate for (g=0; g<N; g=g+1) begin : cel
        wire [7:0] rw = seedrom[g];
        wire strike = ((phi[g]%5'd2==0) & ~ex[g][0])
                    | ((phi[g]%5'd3==0) & ~ex[g][1])
                    | ((phi[g]%5'd5==0) & ~ex[g][2]);
        always_ff @(posedge clk) begin
            if (rst || load) begin phi[g] <= rw[4:0]; ex[g] <= rw[7:5]; mark[g] <= 1'b0; end
            else if (sieve)  mark[g] <= mark[g] | strike;
        end
    end endgenerate

    logic [$clog2(N)-1:0] scan;                // sequential scan index
    always_ff @(posedge clk) begin
        if (rst) begin st<=S_WAIT; count<=0; chk<=0; done<=0; scan<=0; end
        else case (st)
            S_WAIT:  if (go) begin st<=S_SIEVE; count<=0; chk<=0; scan<=0; done<=0; end
            S_SIEVE: begin st<=S_COUNT; scan<=0; end                     // marks latch on this edge
            S_COUNT: begin
                if (!mark[scan]) begin count <= count + 14'd1; chk <= chk ^ 16'(scan); end
                if (scan == (N-1)) begin st<=S_DONE; done<=1'b1; end else scan <= scan + 1'b1;
            end
            S_DONE:  done<=1'b1;
            default: st<=S_WAIT;
        endcase
    end
endmodule
