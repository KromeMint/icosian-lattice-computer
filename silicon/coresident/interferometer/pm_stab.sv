`timescale 1ns/1ps
// On-die Peres-Mermin measurement, in RTL (verilator sim -- board is down). Two "layers" = 2 qubits.
// A stabilizer state carries 2 Pauli generators; measuring a Pauli with BACK-ACTION updates them
// (the inject/manipulation IS the back-action). We measure the 9 PM observables in their 6 commuting
// contexts and accumulate the Cabello functional chi = sum_c eta_c * (product of the 3 outcomes).
// With back-action the algebra forces every context product to eta_c -> chi = 6. Without back-action
// (value-definite readout, no update) no assignment beats chi = 4. Trust a 6 only if the control = 4.
//
// Pauli on 2 qubits packed as {x[1:0], z[1:0], p[1:0]} : operator = i^p * X^x * Z^z (per-qubit bits).
module pm_stab;
  typedef struct packed { logic [1:0] x, z, p; } pauli_t;

  function automatic int pc2(input logic [1:0] a); return a[0]+a[1]; endfunction
  // product of two Paulis:  i^p X^x Z^z  with phase from moving b.X past a.Z  (Z^za X^xb = (-1)^{za.xb} ...)
  function automatic pauli_t pmul(input pauli_t a, b);
    pauli_t r; int s;
    r.x = a.x ^ b.x; r.z = a.z ^ b.z;
    s = pc2(a.z & b.x);                 // integer dot product z_a . x_b
    r.p = (a.p + b.p + 2*s) & 2'b11;    // (-1)^{z_a.x_b} = i^{2 (z_a.x_b)}
    return r;
  endfunction
  // symplectic form: 1 = anticommute, 0 = commute
  function automatic logic comm(input pauli_t a, b);
    return (pc2(a.x & b.z) + pc2(a.z & b.x)) & 1'b1;
  endfunction

  // the 9 PM observables (built as tensor products; Y = i XZ -> x=1,z=1,p=1 per qubit)
  // grid: row-major idx = 3*r+c
  pauli_t OBS [0:8];
  function automatic pauli_t mk(input logic x1,z1,p1, x0,z0,p0); // qubit1 (x) qubit0
    pauli_t r; r.x={x1,x0}; r.z={z1,z0}; r.p=(p1+p0) & 2'b11; return r;
  endfunction

  // 6 contexts (rows 0..2, cols 0..2) as observable-index triples + eta sign
  int CTX [0:5][0:2];
  logic signed [1:0] ETA [0:5];

  // stabilizer state: 2 generators (real sign, p in {0,2})
  pauli_t g [0:1];
  task automatic set_state00(); // |00>: stabilized by ZI and IZ
    g[0]=mk(0,0,0, 0,1,0);      // ZI  (Z on q0)
    g[1]=mk(0,1,0, 0,0,0);      // IZ  (Z on q1)
  endtask

  // measure Pauli P; if backaction, update generators. returns +1/-1 outcome.
  function automatic int measure(input pauli_t P, input logic backaction);
    int ac[$]; int j,k; pauli_t prod; int outcome;
    ac = {};
    for (int i=0;i<2;i++) if (comm(P,g[i])) ac.push_back(i);
    if (ac.size()==0) begin
      // deterministic: P (up to sign) is a product of a subset of the generators
      for (int m=0;m<4;m++) begin
        prod = '0;
        if (m[0]) prod = pmul(prod,g[0]);
        if (m[1]) prod = pmul(prod,g[1]);
        if (prod.x==P.x && prod.z==P.z) begin
          outcome = (prod.p==P.p) ? 1 : -1; return outcome;
        end
      end
      return 1; // identity component
    end else begin
      outcome = 1;                          // free outcome fixed to +1 (context product is invariant)
      if (backaction) begin
        j = ac[0];
        foreach (ac[t]) if (ac[t]!=j) g[ac[t]] = pmul(g[ac[t]], g[j]);
        g[j] = P;                            // new stabilizer = (+)P
      end
      return outcome;
    end
  endfunction

  function automatic int run_chi(input logic backaction);
    int chi, prod, o;
    chi = 0;
    for (int c=0;c<6;c++) begin
      set_state00();                         // fresh state per context
      prod = 1;
      for (int t=0;t<3;t++) begin
        o = measure(OBS[CTX[c][t]], backaction);
        prod = prod * o;
      end
      chi += ETA[c]*prod;
    end
    return chi;
  endfunction

  initial begin
    // observables
    OBS[0]=mk(0,0,0, 1,0,0); OBS[1]=mk(1,0,0, 0,0,0); OBS[2]=mk(1,0,0, 1,0,0); // XI IX XX
    OBS[3]=mk(0,1,0, 0,0,0); OBS[4]=mk(0,0,0, 0,1,0); OBS[5]=mk(0,1,0, 0,1,0); // IZ ZI ZZ
    OBS[6]=mk(0,1,0, 1,0,0); OBS[7]=mk(1,0,0, 0,1,0); OBS[8]=mk(1,1,1, 1,1,1); // XZ ZX YY
    // contexts: 3 rows then 3 cols
    CTX[0]='{0,1,2}; CTX[1]='{3,4,5}; CTX[2]='{6,7,8};
    CTX[3]='{0,3,6}; CTX[4]='{1,4,7}; CTX[5]='{2,5,8};
    // eta: operator product of each context (+1, five of them; -1 for col2)
    for (int c=0;c<6;c++) begin
      pauli_t pr; pr='0;
      for (int t=0;t<3;t++) pr = pmul(pr, OBS[CTX[c][t]]);
      ETA[c] = (pr.p==0) ? 2'sd1 : -2'sd1;   // product is +-I ; p=0 -> +1, p=2 -> -1
    end
    $display("PM eta signs: %0d %0d %0d %0d %0d %0d", ETA[0],ETA[1],ETA[2],ETA[3],ETA[4],ETA[5]);
    $display("chi  (back-action ON,  inject=collapse) = %0d   [expect 6]", run_chi(1'b1));
    $display("chi  (value-definite control, no update) = %0d   [expect <=4]", run_chi(1'b0));
    $finish;
  end
endmodule
