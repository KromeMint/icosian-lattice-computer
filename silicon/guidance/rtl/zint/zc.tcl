read_verilog -sv {zclock.sv zcm_c.sv}
synth_design -top zclock -part xck26-sfvc784-2LV-c -mode out_of_context -no_srlextract -max_dsp 0
set lut [llength [get_cells -hier -filter {PRIMITIVE_GROUP == CLB && REF_NAME =~ LUT*}]]
set ff  [llength [get_cells -hier -filter {PRIMITIVE_GROUP == REGISTER}]]
set c8  [llength [get_cells -hier -filter {REF_NAME == CARRY8}]]
set dsp [llength [get_cells -hier -filter {REF_NAME == DSP48E2}]]
if {[llength [get_cells -hier]] == 0} { puts "ZC_QUERY_BROKEN"; exit 2 }
puts "ZC_CELLS CLBLUT=$lut FF=$ff CARRY8=$c8 DSP48E2=$dsp"
create_clock -name clk -period 10.000 [get_ports clk]
set p [get_timing_paths -max_paths 1 -nworst 1 -delay_type max]
set dp [expr {10.0 - [get_property SLACK $p]}]
puts "ZC_TIMING endpoints=[llength [get_timing_paths -max_paths 100000 -delay_type max]] datapath=[format %.3f $dp] fmax=[format %.1f [expr {1000.0/$dp}]] levels=[get_property LOGIC_LEVELS $p]"
