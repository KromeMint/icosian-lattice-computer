// IAM Boolean v0.1 candidate RTL: signed ternary local gate.
// truth[0:3] means 00,01,10,11 (index = 2*x+y).
// Phase convention 0 -> +1, 1 -> -1.
// This source is a proposed local datapath, not routed/board-validated RTL.
module iam_ternary_gate(
    input logic [3:0] truth,
    input logic signed [1:0] a_s, a_d, b_s, b_d,
    output logic signed [1:0] out_s, out_d,
    output logic valid
);
    integer t0,t1,t2,t3,c0,cy,cx,cxy;
    integer as_i,ad_i,bs_i,bd_i,ps,pd,sn,dn;
    function automatic logic valid_pair(input integer s, input integer d);
        return (((s==1)||(s==-1)) && d==0) ||
               (((d==1)||(d==-1)) && s==0);
    endfunction
    always_comb begin
        // Four Walsh numerators, all exact integers; common denominator four.
        t0 = truth[0] ? -1 : 1;
        t1 = truth[1] ? -1 : 1;
        t2 = truth[2] ? -1 : 1;
        t3 = truth[3] ? -1 : 1;
        c0=t0+t1+t2+t3;
        cy=t0-t1+t2-t3;
        cx=t0+t1-t2-t3;
        cxy=t0-t1-t2+t3;
        as_i=$signed(a_s);ad_i=$signed(a_d);
        bs_i=$signed(b_s);bd_i=$signed(b_d);
        ps=as_i*bs_i+ad_i*bd_i;
        pd=as_i*bd_i+ad_i*bs_i;
        sn=c0+cy*bs_i+cx*as_i+cxy*ps;
        dn=cy*bd_i+cx*ad_i+cxy*pd;
        valid=valid_pair(as_i,ad_i) && valid_pair(bs_i,bd_i) &&
              ((sn%4)==0) && ((dn%4)==0) && valid_pair(sn/4,dn/4);
        out_s=2'sd0;out_d=2'sd0;
        if(valid) begin
            out_s=sn/4;
            out_d=dn/4;
        end
    end
endmodule

// Four independently controlled local lanes. This is not the global SAT
// coefficient store; aperture/scale and dependency masks remain software state.
module iam_ternary4(
    input logic [3:0] truth,
    input logic signed [1:0] a_s[0:3],a_d[0:3],b_s[0:3],b_d[0:3],
    output logic signed [1:0] out_s[0:3],out_d[0:3],
    output logic [3:0] valid
);
    for(genvar i=0;i<4;i++) begin:lane
        iam_ternary_gate g(.truth(truth),.a_s(a_s[i]),.a_d(a_d[i]),
            .b_s(b_s[i]),.b_d(b_d[i]),.out_s(out_s[i]),.out_d(out_d[i]),.valid(valid[i]));
    end
endmodule

// Per-clock antipodal phase selection; C^15 is the negative orientation.
module iam_h30_phase_mask(
    input logic [3:0] mask,
    input logic [4:0] phase[0:3],
    output logic [4:0] next_phase[0:3],
    output logic valid
);
    always_comb begin
        valid=1;
        for(integer c=0;c<4;c++) begin
            next_phase[c]=phase[c];
            if(phase[c]>=5'd30) valid=0;
            else if(mask[c]) begin
                if(phase[c]>=5'd15) next_phase[c]=phase[c]-5'd15;
                else next_phase[c]=phase[c]+5'd15;
            end
        end
    end
endmodule
