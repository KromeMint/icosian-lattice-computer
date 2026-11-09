read_verilog -sv {zorbit.sv zpairform.sv zpair8.sv ztick8.sv ztick8_inv.sv ../../../../rtl/golden_mul_cp.sv}
synth_design -top zorbit -part xck26-sfvc784-2LV-c -mode out_of_context -no_srlextract -max_dsp 0
create_clock -name clk -period 2.000 [get_ports clk]
puts "EP_UNREG total_endpoints=[llength [get_timing_paths -max_paths 100000 -delay_type max]]"
puts "EP_UNREG worst=[get_property SLACK [get_timing_paths -max_paths 1 -nworst 1 -delay_type max]]"
set p [get_timing_paths -max_paths 1 -nworst 1 -delay_type max]
puts "EP_UNREG endpoint=[get_property ENDPOINT_PIN $p]"
puts "EP_UNREG startpoint=[get_property STARTPOINT_PIN $p]"
