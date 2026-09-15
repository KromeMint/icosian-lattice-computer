`timescale 1ns/1ps
// binary residue counters (adder+compare) — the current deepwheel style
module resbank_bin(input logic clk,rst, input logic [15:0] n, output logic strike);
  localparam int NP=12;
  logic [2:0] c0; wire hit0=(c0==3'd0)&&(n!=16'd7);
  always_ff @(posedge clk) if(rst) c0<=3'd3; else begin automatic logic [3:0] nx=c0+4'd2; c0<=(nx>=4'd7)?(nx-4'd7):nx[2:0]; end
  logic [3:0] c1; wire hit1=(c1==4'd0)&&(n!=16'd11);
  always_ff @(posedge clk) if(rst) c1<=4'd6; else begin automatic logic [4:0] nx=c1+5'd8; c1<=(nx>=5'd11)?(nx-5'd11):nx[3:0]; end
  logic [3:0] c2; wire hit2=(c2==4'd0)&&(n!=16'd13);
  always_ff @(posedge clk) if(rst) c2<=4'd4; else begin automatic logic [4:0] nx=c2+5'd4; c2<=(nx>=5'd13)?(nx-5'd13):nx[3:0]; end
  logic [4:0] c3; wire hit3=(c3==5'd0)&&(n!=16'd17);
  always_ff @(posedge clk) if(rst) c3<=5'd0; else begin automatic logic [5:0] nx=c3+6'd13; c3<=(nx>=6'd17)?(nx-6'd17):nx[4:0]; end
  logic [4:0] c4; wire hit4=(c4==5'd0)&&(n!=16'd19);
  always_ff @(posedge clk) if(rst) c4<=5'd17; else begin automatic logic [5:0] nx=c4+6'd11; c4<=(nx>=6'd19)?(nx-6'd19):nx[4:0]; end
  logic [4:0] c5; wire hit5=(c5==5'd0)&&(n!=16'd23);
  always_ff @(posedge clk) if(rst) c5<=5'd17; else begin automatic logic [5:0] nx=c5+6'd7; c5<=(nx>=6'd23)?(nx-6'd23):nx[4:0]; end
  logic [4:0] c6; wire hit6=(c6==5'd0)&&(n!=16'd29);
  always_ff @(posedge clk) if(rst) c6<=5'd17; else begin automatic logic [5:0] nx=c6+6'd1; c6<=(nx>=6'd29)?(nx-6'd29):nx[4:0]; end
  logic [4:0] c7; wire hit7=(c7==5'd0)&&(n!=16'd31);
  always_ff @(posedge clk) if(rst) c7<=5'd17; else begin automatic logic [5:0] nx=c7+6'd30; c7<=(nx>=6'd31)?(nx-6'd31):nx[4:0]; end
  logic [5:0] c8; wire hit8=(c8==6'd0)&&(n!=16'd37);
  always_ff @(posedge clk) if(rst) c8<=6'd17; else begin automatic logic [6:0] nx=c8+7'd30; c8<=(nx>=7'd37)?(nx-7'd37):nx[5:0]; end
  logic [5:0] c9; wire hit9=(c9==6'd0)&&(n!=16'd41);
  always_ff @(posedge clk) if(rst) c9<=6'd17; else begin automatic logic [6:0] nx=c9+7'd30; c9<=(nx>=7'd41)?(nx-7'd41):nx[5:0]; end
  logic [5:0] c10; wire hit10=(c10==6'd0)&&(n!=16'd43);
  always_ff @(posedge clk) if(rst) c10<=6'd17; else begin automatic logic [6:0] nx=c10+7'd30; c10<=(nx>=7'd43)?(nx-7'd43):nx[5:0]; end
  logic [5:0] c11; wire hit11=(c11==6'd0)&&(n!=16'd47);
  always_ff @(posedge clk) if(rst) c11<=6'd17; else begin automatic logic [6:0] nx=c11+7'd30; c11<=(nx>=7'd47)?(nx-7'd47):nx[5:0]; end
  assign strike = hit0|hit1|hit2|hit3|hit4|hit5|hit6|hit7|hit8|hit9|hit10|hit11;
endmodule