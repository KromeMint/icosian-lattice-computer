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
// coupling_layer -- THE AI LAYER, in RTL, to the specification the measurements forced.
//
// WHY THIS SHAPE (every piece derived, none chosen):
//   MIXING        the ADJACENCY graph (12-regular, diameter 5). NOT the tick -- measured, the tick
//                 and the seam mix NO nodes: with either, every node depends on exactly ONE source
//                 at EVERY depth (1/120). The tick is the clock; adjacency is the wave.
//   PARTITION     TICK-PHASE PARITY. The adjacency splits 12 = 7 + 5 uniformly across it, so every
//                 updated node sees exactly 7 sources -- min 7, mean 7.00, 0 dead. The antipodal
//                 split (which I chose first *because* it is derived from the carrier) gives
//                 2.40/12 with 20 DEAD nodes and never converges in 20 layers.
//   NONLINEARITY  the position-dependent seam at the 12 seam nodes -- ONE SUBTRACT.
//   INVERTIBILITY coupling form: forward ADDS the mix, inverse SUBTRACTS it. Exact for ANY mixing
//                 function, so no constraint is placed on the nonlinearity. 0 stored activations.
//   DEPTH         7 layers = full receptive field over all 120 nodes (1.4x the graph diameter).
//
// No multiply and no divide anywhere: the mix is a SUM of 7 terms, the seam is a SUBTRACT, and the
// tick is a permutation (0 LUT, Logic Levels 0, measured on two routed engines).
`default_nettype none
module coupling_layer #(parameter int W = 16) (
    input  var logic clk, rst,
    input  var logic fwd,                             // 1 = forward (add), 0 = inverse (subtract)
    input  var logic step,
    input  var logic load,
    input  var logic [120*2*W-1:0] x_in,
    output var logic [120*2*W-1:0] y_out
);
  logic [6:0] ADJ   [0:120*12-1];
  logic [6:0] PAR   [0:119];                          // 1 = source half (even tick phase)
  logic [6:0] Ctick [0:119];
  logic       IS_SEAM [0:119];
  initial begin
    $readmemh({`ICL_ROOT, "/sim144/rom_adj.hex"}, ADJ);
    $readmemh({`ICL_ROOT, "/sim144/rom_parity.hex"}, PAR);
    $readmemh({`ICL_ROOT, "/silicon/coresident/interferometer/rom_tick.hex"}, Ctick);
    for (int i = 0; i < 120; i++) IS_SEAM[i] = 1'b0;
    IS_SEAM[0]=1; IS_SEAM[13]=1; IS_SEAM[32]=1; IS_SEAM[55]=1;  IS_SEAM[57]=1;  IS_SEAM[58]=1;
    IS_SEAM[61]=1; IS_SEAM[62]=1; IS_SEAM[64]=1; IS_SEAM[87]=1; IS_SEAM[106]=1; IS_SEAM[119]=1;
  end

  logic [120*2*W-1:0] st;
  assign y_out = st;

  // the mixing function: sum the FIRST component of this node's source-half neighbours.
  // A SUM of 7 terms. No multiply.
  function automatic logic signed [W-1:0] mix_of(input logic [120*2*W-1:0] s, input int i);
    logic signed [W-1:0] acc;
    int nb;
    acc = '0;
    for (int k = 0; k < 12; k++) begin
      nb = ADJ[i*12 + k];
      if (PAR[nb][0]) acc = acc + $signed(s[nb*2*W +: W]);
    end
    return acc;
  endfunction

  logic [120*2*W-1:0] nxt;
  always_comb begin
    logic signed [W-1:0] a, b, m;
    logic [120*2*W-1:0] t;
    // ⛔ UNCONDITIONAL DEFAULT, or Vivado infers a LATCH for nxt. The first build emitted
    //   "WARNING: [Synth 8-327] inferring latch for variable 'nxt_reg'" and then reported
    //   "3840 register/latch pins with no clock driven by root clock pin: fwd" -- half the
    //   registers unclocked, and a vacuous "timing met". I had grepped only for ^ERROR.
    //   ⇒ "0 errors" IS NOT "clean". Grep the WARNINGS too.
    nxt = st;
    t   = st;
    // ⚑ ORDER MATTERS. forward = COUPLE then SEAM, so inverse = SEAM then UN-COUPLE. The seam can
    //   touch source-half nodes, so the mix must be evaluated on the state the forward pass saw.
    if (fwd) begin
      t = st;
      for (int i = 0; i < 120; i++)
        if (!PAR[i][0]) begin
          b = $signed(st[i*2*W + W +: W]);
          m = mix_of(st, i);
          t[i*2*W + W +: W] = b + m;
        end
      for (int i = 0; i < 120; i++)
        if (IS_SEAM[i]) begin
          a = $signed(t[i*2*W +: W]);
          b = $signed(t[i*2*W + W +: W]);
          t[i*2*W + W +: W] = a - b;
        end
      // 3. TICK -- rotates the partition so BOTH halves get updated across layers. ⛔ I left this
      //    out of the first RTL version and only 66/120 nodes ever changed: without it the source
      //    half is permanently frozen and the depth-7 receptive field cannot happen.
      for (int i = 0; i < 120; i++) nxt[Ctick[i]*2*W +: 2*W] = t[i*2*W +: 2*W];
    end else begin
      for (int i = 0; i < 120; i++) t[i*2*W +: 2*W] = st[Ctick[i]*2*W +: 2*W];   // UNTICK first
      for (int i = 0; i < 120; i++)            // then undo the seam (it is an involution)
        if (IS_SEAM[i]) begin
          a = $signed(t[i*2*W +: W]);
          b = $signed(t[i*2*W + W +: W]);
          t[i*2*W + W +: W] = a - b;
        end
      nxt = t;
      for (int i = 0; i < 120; i++)            // then un-couple, mixing on the recovered state
        if (!PAR[i][0]) begin
          b = $signed(t[i*2*W + W +: W]);
          m = mix_of(t, i);
          nxt[i*2*W + W +: W] = b - m;
        end
    end
  end

  always_ff @(posedge clk) begin
    if (rst)       st <= '0;
    else if (load) st <= x_in;
    else if (step) st <= nxt;
  end
endmodule
`default_nettype wire
