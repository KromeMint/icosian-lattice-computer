read_verilog -sv {znb_norm.sv}
synth_design -top znbody_norm -part xck26-sfvc784-2LV-c -mode out_of_context -no_srlextract -max_dsp 0
set lut [llength [get_cells -hier -filter {PRIMITIVE_GROUP == CLB && REF_NAME =~ LUT*}]]
set c8 [llength [get_cells -hier -filter {REF_NAME == CARRY8}]]
if {[llength [get_cells -hier]] == 0} { puts "QB"; exit 2 }
puts "STAGE_norm CLBLUT=$lut CARRY8=$c8"
