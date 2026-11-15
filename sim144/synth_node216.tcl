set ROOT [file normalize [file join [file dirname [info script]] ..]]
source $ROOT/silicon/scripts/common.tcl
read_verilog -sv "$ROOT/sim144/node216_pair.sv
                  $ROOT/sim144/node216_fwd.sv
                  $ROOT/sim144/node216_inv.sv"
synth_design -top node216_pair -part xck26-sfvc784-2LV-c -mode out_of_context
report_utilization -file [file join $reports_root util_node216.rpt]
puts "NODE216 SYNTH DONE"
