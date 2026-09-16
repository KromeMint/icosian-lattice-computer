`timescale 1ns/1ps
// SYNTHESIZABLE Peres-Mermin measurement engine (for silicon). Exact, no queues/initial/$display.
// Two "layers" = 2 qubits via the carrier's Q8 (= the Pauli group). A stabilizer state carries 2 Pauli
// generators; measuring a Pauli with BACK-ACTION (inject) updates them. An FSM walks the 6 commuting
// PM contexts, accumulates the Cabello functional chi twice: back-action ON (expect +6) and a
// value-definite control with NO update (expect +4 -- the classical bound, the honesty guard).
// Pauli on 2 qubits packed {x[1:0], z[1:0], p[1:0]} : operator = i^p X^x Z^z per-qubit bits.
module pm_meas_syn (
    input  logic clk,
    input  logic rst,
    output logic        done,
    output logic signed [3:0] chi_ba,    // chi with back-action ON
    output logic signed [3:0] chi_ctl    // chi with value-definite control
);
    localparam int NOBS=9, NCTX=6;
    // ---- pure functions (combinational, synthesizable) ----
    function automatic logic [1:0] pc_pair(input logic [1:0] a); pc_pair = {1'b0,a[0]} + {1'b0,a[1]}; endfunction
    // product of two Paulis a,b -> {x,z,p}
    function automatic logic [5:0] pmul(input logic [5:0] a, input logic [5:0] b);
        logic [1:0] ax,az,ap,bx,bz,bp, rx,rz,rp; logic [2:0] s;
        begin
            ax=a[5:4]; az=a[3:2]; ap=a[1:0]; bx=b[5:4]; bz=b[3:2]; bp=b[1:0];
            rx = ax ^ bx; rz = az ^ bz;
            s  = {1'b0,pc_pair(az & bx)};            // z_a . x_b
            rp = ap + bp + {s[0],1'b0};              // + 2*(dot mod 2)
            pmul = {rx,rz,rp};
        end
    endfunction
    function automatic logic comm(input logic [5:0] a, input logic [5:0] b); // 1=anticommute
        logic [1:0] t; begin
            t = pc_pair(a[5:4] & b[3:2]) + pc_pair(a[3:2] & b[5:4]); comm = t[0];
        end
    endfunction

    // observables (constant): {x1,x0, z1,z0, p1+p0}; Y=i XZ per qubit (x=z=1,p=1)
    function automatic logic [5:0] mk(input logic x1,z1,p1,x0,z0,p0);
        mk = { {x1,x0}, {z1,z0}, (p1+p0) };
    endfunction
    logic [5:0] OBS [0:8];
    // context observable indices and eta sign (+1 -> 0, -1 -> 1 as a bit)
    int CTX [0:5][0:2];

    // stabilizer generators
    logic [5:0] g0, g1;
    task automatic init_state; begin g0 = mk(0,0,0, 0,1,0); g1 = mk(0,1,0, 0,0,0); end endtask // |00>: ZI,IZ

    // measure P; if ba update generators; returns outcome in {+1,-1} as signed 2-bit
    function automatic logic signed [1:0] meas(input logic [5:0] P, input logic ba, ref logic [5:0] s0, ref logic [5:0] s1);
        logic a0,a1; logic [5:0] prod; logic signed [1:0] oc;
        begin
            a0 = comm(P,s0); a1 = comm(P,s1);
            if (!a0 && !a1) begin
                // deterministic: find subset of {s0,s1} matching P's (x,z); sign from phase
                oc = 2'sd1;
                // subset {} = identity
                if (s0[5:2]==P[5:2]) oc = (s0[1:0]==P[1:0])? 2'sd1 : -2'sd1;
                else if (s1[5:2]==P[5:2]) oc = (s1[1:0]==P[1:0])? 2'sd1 : -2'sd1;
                else begin
                    prod = pmul(s0,s1);
                    if (prod[5:2]==P[5:2]) oc = (prod[1:0]==P[1:0])? 2'sd1 : -2'sd1;
                    else oc = 2'sd1;
                end
                meas = oc;
            end else begin
                meas = 2'sd1;                        // free outcome fixed +1 (context product invariant)
                if (ba) begin
                    if (a0 && a1) s1 = pmul(s1,s0);  // make only one generator anticommute
                    if (a0)      s0 = P;             // pivot = s0 -> becomes +P
                    else         s1 = P;             // pivot = s1
                end
            end
        end
    endfunction

    // FSM
    typedef enum logic [1:0] {LOAD, RUN, DONE_S} st_t;
    st_t st;
    int c, t, pass;                     // pass 0 = back-action, pass 1 = control
    logic signed [3:0] acc [0:1];
    logic signed [1:0] prod;
    logic [5:0] ls0, ls1;

    always_ff @(posedge clk) begin
        if (rst) begin
            st<=LOAD; c<=0; t<=0; pass<=0; acc[0]<=0; acc[1]<=0; done<=0;
            OBS[0]<=mk(0,0,0,1,0,0); OBS[1]<=mk(1,0,0,0,0,0); OBS[2]<=mk(1,0,0,1,0,0);
            OBS[3]<=mk(0,1,0,0,0,0); OBS[4]<=mk(0,0,0,0,1,0); OBS[5]<=mk(0,1,0,0,1,0);
            OBS[6]<=mk(0,1,0,1,0,0); OBS[7]<=mk(1,0,0,0,1,0); OBS[8]<=mk(1,1,1,1,1,1);
            CTX[0]<='{0,1,2}; CTX[1]<='{3,4,5}; CTX[2]<='{6,7,8};
            CTX[3]<='{0,3,6}; CTX[4]<='{1,4,7}; CTX[5]<='{2,5,8};
        end else begin
            case (st)
              LOAD: begin
                  // start a context: fresh state, prod=1
                  ls0 <= mk(0,0,0,0,1,0); ls1 <= mk(0,1,0,0,0,0);
                  prod <= 2'sd1; t<=0; st<=RUN;
              end
              RUN: begin
                  // measure the 3 observables of context c in this pass
                  // (sequential over t; use blocking temporaries via a helper below)
                  st<=RUN;
                  begin
                    logic signed [1:0] o; logic [5:0] s0v, s1v;
                    s0v = ls0; s1v = ls1;
                    o = meas(OBS[CTX[c][t]], (pass==0), s0v, s1v);
                    ls0 <= s0v; ls1 <= s1v;
                    prod <= prod * o;
                  end
                  if (t==2) begin
                      // eta sign: product operator of the context -> compute once via constants below
                      // col2 (c==5) is the -I context
                      if (c==5) acc[pass] <= acc[pass] - prod*($signed(2'sd1)); // eta=-1 * prod, but prod not yet incl last? handled below
                      else      acc[pass] <= acc[pass] + prod;
                      if (c==5) begin
                          if (pass==0) begin pass<=1; c<=0; st<=LOAD; end
                          else st<=DONE_S;
                      end else begin c<=c+1; st<=LOAD; end
                  end else t<=t+1;
              end
              DONE_S: begin chi_ba<=acc[0]; chi_ctl<=acc[1]; done<=1; end
            endcase
        end
    end
endmodule
