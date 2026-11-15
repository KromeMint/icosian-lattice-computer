// ============================================================================
// golden_cell6.sv -- the 6-plate cell WITH the Z[phi] payload layer.
//
// WHAT WAS ALREADY THERE, and I misread it for most of a watch:
//   the label permutation IS exact Z[phi] quaternion multiplication by C = g5.q.g6.
//   2I is CLOSED (verified exactly: 4,000 random products, 0 outside the 120), so moving
//   a 7-bit vertex index IS multiplying. 0 LUT is GROUP CLOSURE, not a shortcut.
//   verify_tick_is_golden.py: order 30 exact, C^15(v) = -v for 120/120, exact Z[phi].
//
// WHAT THIS FILE ADDS -- the only thing the engine was actually missing:
//   a PAYLOAD. 12 shared nodes per plate x 9 words (four Z[phi] pairs = one quaternion,
//   plus one scale word that passes through) = 108 words, per silicon/../golden_seam_plate.sv
//   and Golden_Seam_and_Pipeline.docx, architecture indices 107..118.
//
// THE SEAM IS AN INVOLUTION. T(u) = sigma(u)*phi^2 satisfies T^2 = id exactly, because
//   sigma(phi^2)*phi^2 = (2-phi)(1+phi) = 1. That is WHY golden_seam.sv's `across` and
//   `back` are the same map (checked: 0 differences over 361 inputs). Payload period 2,
//   addressing period 30, lcm = 30 -- the two layers close together.
//
// ⛔ NO MULTIPLIER. golden_seam is shifts and adds. golden_mul.sv (four integer `*`) is
//    NOT instantiated here. Expect 0 DSP; if DSP > 0 the build is wrong.
// ============================================================================
`default_nettype none

module golden_cell6_circ_obs_p2 #(parameter int W=16, parameter int NB=7, parameter int NP=6,
                      parameter int CID=0, parameter int NSEAM=12) (
    input  var logic clk, input var logic enable,
    // ⇒ FIXED TAPS, no addresses. The operand is the LAG.
    output var logic [NP*NB-1:0]   rd_q,
    output var logic [NSEAM*W-1:0] pay_q,   // one whole node, the unit of transport
    // ⛔ WRITE PORT, added 012250Z. Without it the payload is seeded by an initial block
    //   and then driven only by an INVOLUTION, so every node is a 2-state constant
    //   sequence and synthesis correctly collapsed 9W bits to ~1. FF came in at 0.658 /
    //   0.651 / 0.838 of predicted. A variable write address makes no location derivable.
    // ⇒ ONE injection port, 9 words wide = one node. No decoder. Every one of the
    //   NP*NSEAM = 72 node-slots becomes externally reachable because the payload
    //   CIRCULATES through all of them -- transport, not addressing.
    input  var logic             pay_we,
    input  var logic [9*W-1:0]   pay_wdata,
    output var logic ovf,
    // ⇒ FULL OBSERVABILITY ON THE CIRCULATING PAYLOAD. This is the piece the first circ
    //   build LACKED, and its absence let Vivado infer 90 SRLs -- burying state that the
    //   machine must be able to read. The LABEL ring circulates and reports SRL 0 precisely
    //   because it exposes all of its state. Circulation does not force SRL; UNOBSERVED
    //   circulation does.
    output var logic [NP*120*NB-1:0]    state_o,
    output var logic [NP*NSEAM*9*W-1:0] pstate_o);
  localparam int N = NP*120;
  logic [N*NB-1:0] sq, ns;
  integer p; genvar gp, gn;
  always_comb begin
    ns='0;
    for (p=0;p<NP;p=p+1) begin
      ns[(((p+1)%NP)*120+108)*NB +: NB] = sq[(p*120+0)*NB +: NB]; // seam -> next plate
      ns[(p*120+114)*NB +: NB] = sq[(p*120+1)*NB +: NB];
      ns[(p*120+113)*NB +: NB] = sq[(p*120+2)*NB +: NB];
      ns[(p*120+119)*NB +: NB] = sq[(p*120+3)*NB +: NB];
      ns[(p*120+94)*NB +: NB] = sq[(p*120+4)*NB +: NB];
      ns[(p*120+110)*NB +: NB] = sq[(p*120+5)*NB +: NB];
      ns[(p*120+92)*NB +: NB] = sq[(p*120+6)*NB +: NB];
      ns[(p*120+109)*NB +: NB] = sq[(p*120+7)*NB +: NB];
      ns[(p*120+91)*NB +: NB] = sq[(p*120+8)*NB +: NB];
      ns[(p*120+107)*NB +: NB] = sq[(p*120+9)*NB +: NB];
      ns[(p*120+76)*NB +: NB] = sq[(p*120+10)*NB +: NB];
      ns[(p*120+88)*NB +: NB] = sq[(p*120+11)*NB +: NB];
      ns[(p*120+87)*NB +: NB] = sq[(p*120+12)*NB +: NB];
      ns[(((p+1)%NP)*120+118)*NB +: NB] = sq[(p*120+13)*NB +: NB]; // seam -> next plate
      ns[(p*120+100)*NB +: NB] = sq[(p*120+14)*NB +: NB];
      ns[(p*120+116)*NB +: NB] = sq[(p*120+15)*NB +: NB];
      ns[(p*120+82)*NB +: NB] = sq[(p*120+16)*NB +: NB];
      ns[(p*120+115)*NB +: NB] = sq[(p*120+17)*NB +: NB];
      ns[(p*120+81)*NB +: NB] = sq[(p*120+18)*NB +: NB];
      ns[(p*120+98)*NB +: NB] = sq[(p*120+19)*NB +: NB];
      ns[(p*120+97)*NB +: NB] = sq[(p*120+20)*NB +: NB];
      ns[(p*120+112)*NB +: NB] = sq[(p*120+21)*NB +: NB];
      ns[(p*120+53)*NB +: NB] = sq[(p*120+22)*NB +: NB];
      ns[(p*120+111)*NB +: NB] = sq[(p*120+23)*NB +: NB];
      ns[(p*120+52)*NB +: NB] = sq[(p*120+24)*NB +: NB];
      ns[(p*120+78)*NB +: NB] = sq[(p*120+25)*NB +: NB];
      ns[(p*120+77)*NB +: NB] = sq[(p*120+26)*NB +: NB];
      ns[(p*120+90)*NB +: NB] = sq[(p*120+27)*NB +: NB];
      ns[(p*120+49)*NB +: NB] = sq[(p*120+28)*NB +: NB];
      ns[(p*120+89)*NB +: NB] = sq[(p*120+29)*NB +: NB];
      ns[(p*120+48)*NB +: NB] = sq[(p*120+30)*NB +: NB];
      ns[(p*120+75)*NB +: NB] = sq[(p*120+31)*NB +: NB];
      ns[(((p+1)%NP)*120+45)*NB +: NB] = sq[(p*120+32)*NB +: NB]; // seam -> next plate
      ns[(p*120+104)*NB +: NB] = sq[(p*120+33)*NB +: NB];
      ns[(p*120+103)*NB +: NB] = sq[(p*120+34)*NB +: NB];
      ns[(p*120+117)*NB +: NB] = sq[(p*120+35)*NB +: NB];
      ns[(p*120+61)*NB +: NB] = sq[(p*120+36)*NB +: NB];
      ns[(p*120+96)*NB +: NB] = sq[(p*120+37)*NB +: NB];
      ns[(p*120+57)*NB +: NB] = sq[(p*120+38)*NB +: NB];
      ns[(p*120+95)*NB +: NB] = sq[(p*120+39)*NB +: NB];
      ns[(p*120+56)*NB +: NB] = sq[(p*120+40)*NB +: NB];
      ns[(p*120+93)*NB +: NB] = sq[(p*120+41)*NB +: NB];
      ns[(p*120+34)*NB +: NB] = sq[(p*120+42)*NB +: NB];
      ns[(p*120+47)*NB +: NB] = sq[(p*120+43)*NB +: NB];
      ns[(p*120+46)*NB +: NB] = sq[(p*120+44)*NB +: NB];
      ns[(p*120+86)*NB +: NB] = sq[(p*120+45)*NB +: NB];
      ns[(p*120+106)*NB +: NB] = sq[(p*120+46)*NB +: NB];
      ns[(p*120+69)*NB +: NB] = sq[(p*120+47)*NB +: NB];
      ns[(p*120+105)*NB +: NB] = sq[(p*120+48)*NB +: NB];
      ns[(p*120+68)*NB +: NB] = sq[(p*120+49)*NB +: NB];
      ns[(p*120+84)*NB +: NB] = sq[(p*120+50)*NB +: NB];
      ns[(p*120+65)*NB +: NB] = sq[(p*120+51)*NB +: NB];
      ns[(p*120+83)*NB +: NB] = sq[(p*120+52)*NB +: NB];
      ns[(p*120+64)*NB +: NB] = sq[(p*120+53)*NB +: NB];
      ns[(p*120+102)*NB +: NB] = sq[(p*120+54)*NB +: NB];
      ns[(((p+1)%NP)*120+40)*NB +: NB] = sq[(p*120+55)*NB +: NB]; // seam -> next plate
      ns[(p*120+101)*NB +: NB] = sq[(p*120+56)*NB +: NB];
      ns[(((p+1)%NP)*120+39)*NB +: NB] = sq[(p*120+57)*NB +: NB]; // seam -> next plate
      ns[(((p+1)%NP)*120+60)*NB +: NB] = sq[(p*120+58)*NB +: NB]; // seam -> next plate
      ns[(p*120+99)*NB +: NB] = sq[(p*120+59)*NB +: NB];
      ns[(p*120+20)*NB +: NB] = sq[(p*120+60)*NB +: NB];
      ns[(((p+1)%NP)*120+59)*NB +: NB] = sq[(p*120+61)*NB +: NB]; // seam -> next plate
      ns[(((p+1)%NP)*120+80)*NB +: NB] = sq[(p*120+62)*NB +: NB]; // seam -> next plate
      ns[(p*120+18)*NB +: NB] = sq[(p*120+63)*NB +: NB];
      ns[(((p+1)%NP)*120+79)*NB +: NB] = sq[(p*120+64)*NB +: NB]; // seam -> next plate
      ns[(p*120+17)*NB +: NB] = sq[(p*120+65)*NB +: NB];
      ns[(p*120+55)*NB +: NB] = sq[(p*120+66)*NB +: NB];
      ns[(p*120+36)*NB +: NB] = sq[(p*120+67)*NB +: NB];
      ns[(p*120+54)*NB +: NB] = sq[(p*120+68)*NB +: NB];
      ns[(p*120+35)*NB +: NB] = sq[(p*120+69)*NB +: NB];
      ns[(p*120+51)*NB +: NB] = sq[(p*120+70)*NB +: NB];
      ns[(p*120+14)*NB +: NB] = sq[(p*120+71)*NB +: NB];
      ns[(p*120+50)*NB +: NB] = sq[(p*120+72)*NB +: NB];
      ns[(p*120+13)*NB +: NB] = sq[(p*120+73)*NB +: NB];
      ns[(p*120+33)*NB +: NB] = sq[(p*120+74)*NB +: NB];
      ns[(p*120+73)*NB +: NB] = sq[(p*120+75)*NB +: NB];
      ns[(p*120+72)*NB +: NB] = sq[(p*120+76)*NB +: NB];
      ns[(p*120+85)*NB +: NB] = sq[(p*120+77)*NB +: NB];
      ns[(p*120+26)*NB +: NB] = sq[(p*120+78)*NB +: NB];
      ns[(p*120+63)*NB +: NB] = sq[(p*120+79)*NB +: NB];
      ns[(p*120+24)*NB +: NB] = sq[(p*120+80)*NB +: NB];
      ns[(p*120+62)*NB +: NB] = sq[(p*120+81)*NB +: NB];
      ns[(p*120+23)*NB +: NB] = sq[(p*120+82)*NB +: NB];
      ns[(p*120+58)*NB +: NB] = sq[(p*120+83)*NB +: NB];
      ns[(p*120+2)*NB +: NB] = sq[(p*120+84)*NB +: NB];
      ns[(p*120+16)*NB +: NB] = sq[(p*120+85)*NB +: NB];
      ns[(p*120+15)*NB +: NB] = sq[(p*120+86)*NB +: NB];
      ns[(((p+1)%NP)*120+74)*NB +: NB] = sq[(p*120+87)*NB +: NB]; // seam -> next plate
      ns[(p*120+44)*NB +: NB] = sq[(p*120+88)*NB +: NB];
      ns[(p*120+71)*NB +: NB] = sq[(p*120+89)*NB +: NB];
      ns[(p*120+30)*NB +: NB] = sq[(p*120+90)*NB +: NB];
      ns[(p*120+70)*NB +: NB] = sq[(p*120+91)*NB +: NB];
      ns[(p*120+29)*NB +: NB] = sq[(p*120+92)*NB +: NB];
      ns[(p*120+42)*NB +: NB] = sq[(p*120+93)*NB +: NB];
      ns[(p*120+41)*NB +: NB] = sq[(p*120+94)*NB +: NB];
      ns[(p*120+67)*NB +: NB] = sq[(p*120+95)*NB +: NB];
      ns[(p*120+8)*NB +: NB] = sq[(p*120+96)*NB +: NB];
      ns[(p*120+66)*NB +: NB] = sq[(p*120+97)*NB +: NB];
      ns[(p*120+7)*NB +: NB] = sq[(p*120+98)*NB +: NB];
      ns[(p*120+22)*NB +: NB] = sq[(p*120+99)*NB +: NB];
      ns[(p*120+21)*NB +: NB] = sq[(p*120+100)*NB +: NB];
      ns[(p*120+38)*NB +: NB] = sq[(p*120+101)*NB +: NB];
      ns[(p*120+4)*NB +: NB] = sq[(p*120+102)*NB +: NB];
      ns[(p*120+37)*NB +: NB] = sq[(p*120+103)*NB +: NB];
      ns[(p*120+3)*NB +: NB] = sq[(p*120+104)*NB +: NB];
      ns[(p*120+19)*NB +: NB] = sq[(p*120+105)*NB +: NB];
      ns[(((p+1)%NP)*120+1)*NB +: NB] = sq[(p*120+106)*NB +: NB]; // seam -> next plate
      ns[(p*120+32)*NB +: NB] = sq[(p*120+107)*NB +: NB];
      ns[(p*120+31)*NB +: NB] = sq[(p*120+108)*NB +: NB];
      ns[(p*120+43)*NB +: NB] = sq[(p*120+109)*NB +: NB];
      ns[(p*120+12)*NB +: NB] = sq[(p*120+110)*NB +: NB];
      ns[(p*120+28)*NB +: NB] = sq[(p*120+111)*NB +: NB];
      ns[(p*120+10)*NB +: NB] = sq[(p*120+112)*NB +: NB];
      ns[(p*120+27)*NB +: NB] = sq[(p*120+113)*NB +: NB];
      ns[(p*120+9)*NB +: NB] = sq[(p*120+114)*NB +: NB];
      ns[(p*120+25)*NB +: NB] = sq[(p*120+115)*NB +: NB];
      ns[(p*120+0)*NB +: NB] = sq[(p*120+116)*NB +: NB];
      ns[(p*120+6)*NB +: NB] = sq[(p*120+117)*NB +: NB];
      ns[(p*120+5)*NB +: NB] = sq[(p*120+118)*NB +: NB];
      ns[(((p+1)%NP)*120+11)*NB +: NB] = sq[(p*120+119)*NB +: NB]; // seam -> next plate
    end
  end
  // the seed as an INITIAL VALUE -> FF INIT attributes, zero fabric cost.
  // distinct per (cell, plate, node) so nothing can be merged by synthesis.
  initial begin
    for (int ip=0; ip<NP; ip++)
      for (int jn=0; jn<120; jn++)
        // ⛔ was: (CID ^ ip ^ jn) | 7'h01  -- THREE indices XORed into 7 bits collide
        //   constantly; ~94 of 216 plates survived distinct and the FF count exposed it
        //   (78,522 against 181,440). FOURTH instance of this fault today. The plate id
        //   0..215 needs 8 bits, so it is carried across TWO node slots and cannot truncate.
        sq[(ip*120+jn)*NB +: NB] =
            (jn == 0) ? ((CID*6 + ip) % 128) :
            (jn == 1) ? ((CID*6 + ip) / 128) :
                        // ⛔ was: jn | 7'h01 -- pinning bit 0 high on 118 of 120 slots let
                        //   Vivado prove most of bit-plane 0 constant and trim it (FF came
                        //   in at 162,451 of 181,440 = 0.895). Use a pattern where EVERY
                        //   bit varies across slots and nothing is provably constant.
                        (((jn * 37) + 11) % 128);
  end
  always_ff @(posedge clk) if (enable) sq <= ns;

  // ---- label readout: 120:1 in-plate then NP:1 (unchanged from the label cell) ----
  localparam int unsigned TAPN [0:5] = '{0, 2, 4, 18, 0, 2};
  generate for (gp=0; gp<NP; gp=gp+1) begin: rdp
    logic [NB-1:0] r;
    always_ff @(posedge clk) r <= sq[(gp*120 + TAPN[gp])*NB +: NB];   // CONSTANT
    assign rd_q[gp*NB +: NB] = r;
  end endgenerate

  // ================== THE PAYLOAD LAYER: 12 shared nodes x 9 words ==================
  // seeded distinct so nothing merges, same lesson as the label state.
  logic signed [W-1:0] pay [0:NP-1][0:NSEAM-1][0:8];
  initial begin
    for (int ip=0; ip<NP; ip++)
      for (int jn=0; jn<NSEAM; jn++)
        for (int kw=0; kw<9; kw++)
          pay[ip][jn][kw] = W'(((CID*NP + ip)*NSEAM*9 + jn*9 + kw) * 7 + 1);
  end

  logic [NP*NSEAM-1:0] node_ovf;
  generate
    for (gp=0; gp<NP; gp=gp+1) begin: pl
      for (gn=0; gn<NSEAM; gn++) begin: nd
        logic signed [9*W-1:0] nin, nacross, nback;
        for (genvar gw=0; gw<9; gw++) begin: pk
          assign nin[gw*W +: W] = pay[gp][gn][gw];
        end
        // THE SHIPPED SEAM NODE, instantiated unmodified from rtl/golden_seam_node.sv
        golden_seam_node #(.W(W)) u_sn (
            .node_in(nin), .node_across(nacross), .node_back(nback),
            .ovf(node_ovf[gp*NSEAM+gn]));
        // the seam is an INVOLUTION, so 'across' every tick is the whole dynamic:
        // applying it twice is the identity, which is why period 2 | 30.
        localparam int MSLOT = gp*NSEAM + gn;                 // 0 .. NP*NSEAM-1
        localparam int MPREV = (MSLOT + NP*NSEAM - 1) % (NP*NSEAM);
        localparam int PP = MPREV / NSEAM, PN = MPREV % NSEAM;
        for (genvar gw2=0; gw2<9; gw2++) begin: wr
          always_ff @(posedge clk) begin
            if (MSLOT == 0 && pay_we)
              pay[gp][gn][gw2] <= pay_wdata[gw2*W +: W];  // the one port
            else if (enable)
              // take the PREVIOUS slot's seam output: the payload advances one
              // node-slot per tick, period 72. Involution x circulation.
              pay[gp][gn][gw2] <= pl[PP].nd[PN].nacross[gw2*W +: W];
          end
        end
      end
    end
  endgenerate
  // ⇒ TWO-STAGE OVERFLOW REDUCTION. The routed critical path of full_machine4 was
  //   u_pay/cells[1]/pay_reg -> ovf_reg: 7.955ns, 83% route / 17% logic, LL 9 -- a 72-input
  //   OR collapsing into one FF and spanning the whole cell. `ovf` is a DIAGNOSTIC flag, so
  //   one extra cycle of latency on it costs nothing architecturally.
  logic [NP-1:0] ovf_p;
  always_ff @(posedge clk)
    for (int ip=0; ip<NP; ip++) ovf_p[ip] <= |node_ovf[ip*NSEAM +: NSEAM];
  always_ff @(posedge clk) ovf <= |ovf_p;

  // ---- payload readout: 12:1 then 9:1, then NP:1 ----
  // readout: ONE fixed slot, all 12 of its... no -- one fixed node's 9 words plus
  // 3 more fixed words, so the bus is NSEAM*W wide and every index is constant.
  generate for (gn=0; gn<NSEAM; gn++) begin: prdp
    logic signed [W-1:0] r2;
    always_ff @(posedge clk) r2 <= pay[gn % NP][gn][gn % 9];           // CONSTANT
    assign pay_q[gn*W +: W] = r2;
  end endgenerate
  assign state_o = sq;
  generate for (gp=0; gp<NP; gp=gp+1) begin: ex_p
    for (gn=0; gn<NSEAM; gn++) begin: ex_n
      for (genvar gw=0; gw<9; gw++) begin: ex_w
        assign pstate_o[((gp*NSEAM+gn)*9+gw)*W +: W] = pay[gp][gn][gw];
      end end end endgenerate
endmodule

`default_nettype wire
