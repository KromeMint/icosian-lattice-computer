read_verilog -sv {zorbit2.sv zpairform.sv zpair8.sv ztick8.sv ztick8_inv.sv
                  ../../../../rtl/golden_mul_cp.sv}
synth_design -top zorbit2 -part xck26-sfvc784-2LV-c -mode out_of_context -no_srlextract -max_dsp 0
set lut [llength [get_cells -hier -filter {PRIMITIVE_GROUP == CLB && REF_NAME =~ LUT*}]]
set ff  [llength [get_cells -hier -filter {PRIMITIVE_GROUP == REGISTER}]]
set c8  [llength [get_cells -hier -filter {REF_NAME == CARRY8}]]
set dsp [llength [get_cells -hier -filter {REF_NAME == DSP48E2}]]
set all [llength [get_cells -hier]]
if {$all == 0} { puts "ZO2_QUERY_BROKEN" ; exit 2 }
puts "ZO2_CELLS total=$all CLBLUT=$lut FF=$ff DSP48E2=$dsp CARRY8=$c8"
create_clock -name clk -period 2.000 [get_ports clk]
puts "ZO2_WNS [get_property SLACK [get_timing_paths -max_paths 1 -nworst 1 -delay_type max]]"
