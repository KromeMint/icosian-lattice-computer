read_verilog -sv {zorbit.sv zpairform.sv zpair8.sv ztick8.sv ztick8_inv.sv
                  ../../../../rtl/golden_mul_cp.sv}
synth_design -top zorbit -part xck26-sfvc784-2LV-c -mode out_of_context -no_srlextract -max_dsp 0
report_utilization -file zo_util.rpt
# ⛔ match REF_NAME EXACTLY -- M14's rule; "DSP*" also matches DSP48E2's 8 sub-cells (M53)
set dsp [llength [get_cells -hier -filter {REF_NAME == DSP48E2}]]
set lut [llength [get_cells -hier -filter {PRIMITIVE_GROUP == CLB && REF_NAME =~ LUT*}]]
set ff  [llength [get_cells -hier -filter {PRIMITIVE_GROUP == REGISTER}]]
set c8  [llength [get_cells -hier -filter {REF_NAME == CARRY8}]]
set all [llength [get_cells -hier]]
puts "ZORBIT_CELLS total=$all CLBLUT=$lut FF=$ff DSP48E2=$dsp CARRY8=$c8"
# POSITIVE CONTROL: the query must find a nonzero cell count, or the query is wrong (M51)
if {$all == 0} { puts "ZORBIT_QUERY_BROKEN" ; exit 2 }
create_clock -name clk -period 2.000 [get_ports clk]
report_timing_summary -file zo_t.rpt
set wns [get_property SLACK [get_timing_paths -max_paths 1 -nworst 1 -delay_type max]]
puts "ZORBIT_WNS $wns at 2.000 ns"
