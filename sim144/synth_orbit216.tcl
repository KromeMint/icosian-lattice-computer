set ROOT [file normalize [file join [file dirname [info script]] ..]]
source $ROOT/silicon/scripts/common.tcl
read_verilog -sv "$ROOT/sim144/orbit216_pair.sv
                  $ROOT/sim144/orbit216_fwd.sv
                  $ROOT/sim144/orbit216_inv.sv"
synth_design -top orbit216_pair -part xck26-sfvc784-2LV-c -mode out_of_context
report_utilization -file [file join $reports_root util_orbit216_srl.rpt]
puts "ORBIT216 SYNTH DONE"
