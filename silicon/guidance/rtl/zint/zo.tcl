read_verilog -sv {zorbit.sv zt_0.sv zt_1.sv zt_2.sv zt_3.sv zt_4.sv zt_5.sv zt_6.sv zt_7.sv
                  zpairform.sv zpair8.sv ztick8.sv ztick8_inv.sv
                  ../../../../rtl/golden_mul_cp.sv}
synth_design -top zorbit -part xck26-sfvc784-2LV-c -mode out_of_context -no_srlextract -max_dsp 0
report_utilization -file zo_util.rpt
set dsp [llength [get_cells -hier -filter {REF_NAME == DSP48E2}]]
set lut [llength [get_cells -hier -filter {PRIMITIVE_GROUP == CLB && REF_NAME =~ LUT*}]]
set ff  [llength [get_cells -hier -filter {PRIMITIVE_GROUP == REGISTER}]]
set c8  [llength [get_cells -hier -filter {REF_NAME == CARRY8}]]
set all [llength [get_cells -hier]]
if {$all == 0} { puts "ZORBIT_QUERY_BROKEN" ; exit 2 }
puts "ZORBIT_CELLS total=$all CLBLUT=$lut FF=$ff DSP48E2=$dsp CARRY8=$c8"
create_clock -name clk -period 2.000 [get_ports clk]
report_timing_summary -file zo_t.rpt
puts "ZORBIT_ENDPOINTS [llength [get_timing_paths -max_paths 100000 -delay_type max]]"
puts "ZORBIT_NOTE timing for this COMBINATIONAL-output build is NOT the readout -- see tree_rd.sv"
