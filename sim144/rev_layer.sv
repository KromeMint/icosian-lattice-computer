// ⛑ REPO-RELATIVE ROMs, 151800Z NOV 26. These $readmemh calls carried an absolute
//   home-directory path, so the module only elaborated on one machine. ICL_ROOT
//   defaults to "." -- run the simulator from the repository root, or override it:
//     under xsim      -- xvlog -d ICL_ROOT=\"/path/to/icosian-lattice-computer\"
//     under Verilator -- -DICL_ROOT='"/path/to/icosian-lattice-computer"'
//   ⛔ the tool name may NOT lead the comment: a comment whose first token is
//     "verilator" (any case) is read as a LINT PRAGMA, and an unknown one is a
//     hard error, not a warning. MEASURED -- it broke the lint on all six files.
`ifndef ICL_ROOT
  `define ICL_ROOT "."
`endif

`timescale 1ns/1ps
// rev_layer -- A REVERSIBLE NETWORK LAYER ON THE CARRIER, IN RTL.
//
// The layer, per analysis/structural_backprop.md (the tick is orthogonal; the fold / Galois conjugate
// IS the backprop adjoint; states recompute backward with ZERO stored activations):
//
//     forward(x) = pseam( tick^1(x) )
//     inverse(y) = tick^-1( pseam(y) )          because pseam is an involution
//
// ⛔ WHY `pseam` AND NOT A GLOBAL SEAM. A global seam COMMUTES with the tick -- the tick permutes
//    POSITIONS, the seam acts on the PAYLOAD at each node, so they touch orthogonal degrees of
//    freedom and a stack of them collapses to seam^n o tick^k. Measured: global seam commutes
//    120/120, so a 4-layer stack recovered its input even with the layers applied in the WRONG
//    ORDER. That is a no-op dressed as a network.
// ⚑ THE FIX IS THE FRAMEWORK'S OWN DESIGN: `golden_seam_node.sv` applies the seam AT THE 12 SEAM
//    NODES ONLY -- position-dependent, so it couples WHERE to WHAT. Measured: agrees with the tick
//    on only 96/120, i.e. it does NOT commute, i.e. it is a real layer.
//
// Payload is a Z[phi] pair (a,b) per node, W bits each. The seam is `(a,b) -> (a, a-b)`: ONE
// SUBTRACT. No multiply, no divide, anywhere.
`default_nettype none
module rev_layer #(parameter int W = 16) (
    input  var logic clk, rst,
    input  var logic fwd,                            // 1 = forward, 0 = inverse
    input  var logic step,
    input  var logic [120*2*W-1:0] x_in,
    input  var logic load,
    output var logic [120*2*W-1:0] y_out
);
  logic [6:0] Ctick [0:119];
  logic [6:0] Cinv  [0:119];
  logic       IS_SEAM [0:119];
  initial begin
    $readmemh({`ICL_ROOT, "/silicon/coresident/interferometer/rom_tick.hex"}, Ctick);
    for (int i = 0; i < 120; i++) IS_SEAM[i] = 1'b0;
    // the shipped 12 Q8 seam nodes -- six antipodal pairs, closed under n -> 119-n
    IS_SEAM[0]=1; IS_SEAM[13]=1; IS_SEAM[32]=1; IS_SEAM[55]=1;  IS_SEAM[57]=1;  IS_SEAM[58]=1;
    IS_SEAM[61]=1; IS_SEAM[62]=1; IS_SEAM[64]=1; IS_SEAM[87]=1; IS_SEAM[106]=1; IS_SEAM[119]=1;
  end
  integer ii;
  initial for (ii = 0; ii < 120; ii = ii + 1) Cinv[Ctick[ii]] = ii[6:0];

  logic [120*2*W-1:0] st;
  assign y_out = st;

  // one node's payload: lo half = a, hi half = b
  function automatic logic [2*W-1:0] seam_of(input logic [2*W-1:0] v);
    logic signed [W-1:0] a, b;
    a = v[W-1:0];
    b = v[2*W-1:W];
    return {(a - b), a};                             // (a,b) -> (a, a-b) : ONE SUBTRACT
  endfunction

  logic [120*2*W-1:0] nxt;
  always_comb begin
    nxt = st;
    if (fwd) begin
      // tick the positions, then seam at the seam nodes
      for (int i = 0; i < 120; i++)
        nxt[Ctick[i]*2*W +: 2*W] = st[i*2*W +: 2*W];
      for (int i = 0; i < 120; i++)
        if (IS_SEAM[i]) nxt[i*2*W +: 2*W] = seam_of(nxt[i*2*W +: 2*W]);
    end else begin
      // seam at the seam nodes, then untick -- the exact inverse
      logic [120*2*W-1:0] t;
      t = st;
      for (int i = 0; i < 120; i++)
        if (IS_SEAM[i]) t[i*2*W +: 2*W] = seam_of(t[i*2*W +: 2*W]);
      for (int i = 0; i < 120; i++)
        nxt[Cinv[i]*2*W +: 2*W] = t[i*2*W +: 2*W];
    end
  end

  always_ff @(posedge clk) begin
    if (rst)       st <= '0;
    else if (load) st <= x_in;
    else if (step) st <= nxt;
  end
endmodule
`default_nettype wire
