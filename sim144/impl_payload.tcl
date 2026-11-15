set ROOT [file normalize [file join [file dirname [info script]] ..]]
source $ROOT/silicon/scripts/common.tcl
read_verilog -sv "$ROOT/sim144/payload_multi.sv
                  $ROOT/sim144/golden_cell6.sv
                  $ROOT/rtl/golden_seam_node.sv
                  $ROOT/rtl/golden_seam.sv
                  $ROOT/rtl/golden_add.sv"
set NC $::env(NCELL)
synth_design -top payload_multi -part xck26-sfvc784-2LV-c -mode out_of_context -generic NCELL=$NC -generic W=8
report_utilization -file [file join $reports_root util_payload_synth_${NC}.rpt]
create_clock -period 40.000 -name clk [get_ports clk]
opt_design
place_design
route_design
report_utilization -file [file join $reports_root util_payload_routed_${NC}.rpt]
report_timing_summary -file [file join $reports_root sta_payload_routed_${NC}.rpt]
puts "PAYLOAD $NC DONE"
