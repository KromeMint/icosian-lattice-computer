read_verilog -sv {zorbit_t.sv zpairform.sv zpair8.sv ztick8.sv ztick8_inv.sv
                  ../../../../rtl/golden_mul_cp.sv}
synth_design -top zorbit_t -part xck26-sfvc784-2LV-c -mode out_of_context -no_srlextract -max_dsp 0
set lut [llength [get_cells -hier -filter {PRIMITIVE_GROUP == CLB && REF_NAME =~ LUT*}]]
set ff  [llength [get_cells -hier -filter {PRIMITIVE_GROUP == REGISTER}]]
set c8  [llength [get_cells -hier -filter {REF_NAME == CARRY8}]]
set all [llength [get_cells -hier]]
if {$all == 0} { puts "ZOT_QUERY_BROKEN" ; exit 2 }
puts "ZOT_CELLS total=$all CLBLUT=$lut FF=$ff CARRY8=$c8"
create_clock -name clk -period 2.000 [get_ports clk]
puts "ZOT_WNS [get_property SLACK [get_timing_paths -max_paths 1 -nworst 1 -delay_type max]]"
report_timing -max_paths 1 -file zot_t.rpt
