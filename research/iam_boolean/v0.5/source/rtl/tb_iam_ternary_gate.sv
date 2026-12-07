`timescale 1ns/1ps
module tb_iam_ternary_gate;
    logic [3:0] truth,mask;
    logic signed [1:0] a_s,a_d,b_s,b_d,out_s,out_d;
    logic valid,phase_valid;
    logic [4:0] phase[0:3],next_phase[0:3];
    integer failures=0, checks=0;
    integer s0,s1,x0,x1,y0,y1;
    integer expected_s,expected_d;
    iam_ternary_gate u(.*);
    iam_h30_phase_mask pm(.mask(mask),.phase(phase),.next_phase(next_phase),.valid(phase_valid));
    function automatic integer phase_sign(input integer bitval);
        return bitval==0 ? 1 : -1;
    endfunction
    initial begin
        for(integer f=0;f<16;f++) begin
            truth=f;
            for(integer a=0;a<4;a++) begin
                for(integer b=0;b<4;b++) begin
                    x0=(a>>1)&1;x1=a&1;y0=(b>>1)&1;y1=b&1;
                    a_s=(phase_sign(x0)+phase_sign(x1))/2;
                    a_d=(phase_sign(x0)-phase_sign(x1))/2;
                    b_s=(phase_sign(y0)+phase_sign(y1))/2;
                    b_d=(phase_sign(y0)-phase_sign(y1))/2;
                    s0=phase_sign((f>>(2*x0+y0))&1);
                    s1=phase_sign((f>>(2*x1+y1))&1);
                    expected_s=(s0+s1)/2;expected_d=(s0-s1)/2;
                    #1;checks++;
                    if(!valid || $signed(out_s)!=expected_s || $signed(out_d)!=expected_d) failures++;
                end
            end
        end
        a_s=2'sd1;a_d=2'sd1;b_s=2'sd1;b_d=2'sd0;
        #1;checks++;if(valid)failures++;
        for(integer f=0;f<16;f++) begin
            mask=f;
            for(integer p=0;p<30;p++) begin
                for(integer c=0;c<4;c++)phase[c]=(p+7*c)%30;
                #1;
                for(integer c=0;c<4;c++)begin
                    checks++;
                    if(!phase_valid || next_phase[c]!=(integer'(phase[c])+15*((f>>c)&1))%30)failures++;
                end
            end
        end
        phase[0]=5'd31;#1;checks++;if(phase_valid)failures++;
        if(failures) $fatal(1,"FAIL %0d / %0d",failures,checks);
        $display("PASS %0d RTL trit/phase checks",checks);
        $finish;
    end
endmodule
