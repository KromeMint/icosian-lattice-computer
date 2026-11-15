set ROOT [file normalize [file join [file dirname [info script]] ..]]
source $ROOT/silicon/scripts/common.tcl
read_verilog -sv "$ROOT/sim144/full_machine3.sv
                  $ROOT/sim144/node156_fwd.sv
                  $ROOT/sim144/node156_inv.sv
                  $ROOT/sim144/payload_multi.sv
                  $ROOT/sim144/golden_cell6.sv
                  $ROOT/sim144/coupling_layer.sv
                  $ROOT/rtl/golden_seam_node.sv
                  $ROOT/rtl/golden_seam.sv
                  $ROOT/rtl/golden_add.sv"
synth_design -top full_machine3 -part xck26-sfvc784-2LV-c -mode out_of_context
report_utilization -file [file join $reports_root util_full3_synth.rpt]
create_clock -period 40.000 -name clk [get_ports clk]
opt_design
place_design
route_design
report_utilization -file [file join $reports_root util_full3_routed.rpt]
report_timing_summary -file [file join $reports_root sta_full3_routed.rpt]
puts "FULL MACHINE ROUTED"
