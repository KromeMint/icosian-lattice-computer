set ROOT [file normalize [file join [file dirname [info script]] ..]]
source $ROOT/silicon/scripts/common.tcl
read_verilog -sv "$ROOT/sim144/node216_pair.sv
                  $ROOT/sim144/node216_fwd.sv
                  $ROOT/sim144/node216_inv.sv"
synth_design -top node216_pair -part xck26-sfvc784-2LV-c -mode out_of_context
create_clock -period 40.000 -name clk [get_ports clk]
opt_design
place_design
phys_opt_design
route_design
report_utilization -file [file join $reports_root util_node216_routed.rpt]
report_timing_summary -file [file join $reports_root sta_node216_routed.rpt]
report_power -file [file join $reports_root power_node216_routed.rpt]
puts "NODE216 ROUTED"
