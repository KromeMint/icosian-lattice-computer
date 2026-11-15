read_verilog -sv {zcasc_u.sv}
synth_design -top zcasc_u -part xck26-sfvc784-2LV-c -mode out_of_context -no_srlextract -max_dsp 0
set lut [llength [get_cells -hier -filter {PRIMITIVE_GROUP == CLB && REF_NAME =~ LUT*}]]
set c8 [llength [get_cells -hier -filter {REF_NAME == CARRY8}]]
if {[llength [get_cells -hier]] == 0} { puts "ZCU_QUERY_BROKEN"; exit 2 }
puts "ZCASC_U CLBLUT=$lut CARRY8=$c8"
