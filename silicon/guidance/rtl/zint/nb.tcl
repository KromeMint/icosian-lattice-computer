read_verilog -sv {znbody.sv}
synth_design -top znbody -part xck26-sfvc784-2LV-c -mode out_of_context -no_srlextract -max_dsp 0
set lut [llength [get_cells -hier -filter {PRIMITIVE_GROUP == CLB && REF_NAME =~ LUT*}]]
set c8 [llength [get_cells -hier -filter {REF_NAME == CARRY8}]]
set dsp [llength [get_cells -hier -filter {REF_NAME == DSP48E2}]]
if {[llength [get_cells -hier]] == 0} { puts "NB_QUERY_BROKEN"; exit 2 }
puts "ZNBODY_SYNTH CLBLUT=$lut CARRY8=$c8 DSP48E2=$dsp"
