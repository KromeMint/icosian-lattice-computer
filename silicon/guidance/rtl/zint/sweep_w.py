#!/usr/bin/env python3
"""sweep_w.py -- IS WIDTH THE TIMING LEVER? The carry depth said so; measure it.
Emits a TIMED variant (registered num + registered outputs) at each WP so the readout
actually has an endpoint -- M81's lesson: an unregistered output is not a measurement.
"""
import sys, os, re, copy, subprocess
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import gen_zorbit as G

def timed_variant(path_in, path_out, top):
    src = open(path_in).read()
    W = int(re.search(r"parameter int W\s+=\s+(\d+)", src).group(1))
    WN = int(re.search(r"parameter int WN\s+=\s+(\d+)", src).group(1))
    s = src.replace("module zorbit #(", f"module {top} #(")
    s = s.replace("""  logic signed [WN-1:0] num [0:7];
  logic pf;""", """  logic signed [WN-1:0] num [0:7];
  logic signed [WN-1:0] numr [0:7];
  logic pf;""")
    s = s.replace("  // THE PROJECTION.",
                  "  always_ff @(posedge clk) if (en) for (int i = 0; i < 8; i++) numr[i] <= num[i];\n\n  // THE PROJECTION.", 1)
    s = re.sub(r"\.x\(W'\(num\[(\d)\]\)\), \.y\(W'\(num\[(\d)\]\)\)",
               r".x(W'(numr[\1])), .y(W'(numr[\2]))", s)
    s = s.replace("""  always_comb begin
    X[0] = (ra[0] + ra[1] + ra[2] + ra[3]) - W'(EPSXA);
    X[1] = (rb[0] + rb[1] + rb[2] + rb[3]) - W'(EPSXB);
    Y[0] = (ia[0] + ia[1] + ia[2] + ia[3]) - W'(EPSYA);
    Y[1] = (ib[0] + ib[1] + ib[2] + ib[3]) - W'(EPSYB);
  end""", """  always_ff @(posedge clk) if (en) begin
    X[0] <= (ra[0] + ra[1] + ra[2] + ra[3]) - W'(EPSXA);
    X[1] <= (rb[0] + rb[1] + rb[2] + rb[3]) - W'(EPSXB);
    Y[0] <= (ia[0] + ia[1] + ia[2] + ia[3]) - W'(EPSYA);
    Y[1] <= (ib[0] + ib[1] + ib[2] + ib[3]) - W'(EPSYB);
  end""")
    assert "always_ff @(posedge clk) if (en) begin\n    X[0] <=" in s, "output register not applied"
    open(path_out, "w").write(s)
    return W, WN

if __name__ == "__main__":
    rows = []
    for WP in (6, 8, 10, 12, 14):
        b = G.build(WS=WP, WP=WP, rot=0, lit_margin=200.0)
        G.emit(b, "/dev/shm/sw.sv", "/dev/shm/sw.vh")
        src = open("/dev/shm/sw.sv").read()
        open("/dev/shm/sw_in.sv", "w").write(src)
        W, WN = timed_variant("/dev/shm/sw_in.sv", f"sw_{WP}.sv", f"sw_{WP}")
        tcl = f"""
read_verilog -sv {{sw_{WP}.sv zpairform.sv zpair8.sv ztick8.sv ztick8_inv.sv
                  ../../../../rtl/golden_mul_cp.sv}}
synth_design -top sw_{WP} -part xck26-sfvc784-2LV-c -mode out_of_context -no_srlextract -max_dsp 0
set lut [llength [get_cells -hier -filter {{PRIMITIVE_GROUP == CLB && REF_NAME =~ LUT*}}]]
set ff  [llength [get_cells -hier -filter {{PRIMITIVE_GROUP == REGISTER}}]]
set c8  [llength [get_cells -hier -filter {{REF_NAME == CARRY8}}]]
set all [llength [get_cells -hier]]
if {{$all == 0}} {{ puts "SW_QUERY_BROKEN" ; exit 2 }}
create_clock -name clk -period 10.000 [get_ports clk]
set p [get_timing_paths -max_paths 1 -nworst 1 -delay_type max]
set s [get_property SLACK $p]
set lv [get_property LOGIC_LEVELS $p]
puts "SWRES WP={WP} W=$W LUT=$lut FF=$ff CARRY8=$c8 datapath=[format %.3f [expr {{10.0-$s}}]] fmax=[format %.1f [expr {{1000.0/(10.0-$s)}}]] levels=$lv err={b['worst_m']:.4f}"
"""
        open(f"/dev/shm/sw_{WP}.tcl", "w").write(tcl)
        print(f"generated sw_{WP}.sv  W={W}  err={b['worst_m']:.4f} m", flush=True)
