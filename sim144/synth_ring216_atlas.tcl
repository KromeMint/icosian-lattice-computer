set ROOT [file normalize [file join [file dirname [info script]] ..]]
source $ROOT/silicon/scripts/common.tcl
read_verilog -sv "$ROOT/sim144/ring216_atlas.sv
                  $ROOT/sim144/ring216_fwd_atlas.sv
                  $ROOT/sim144/ring216_inv_atlas.sv"
synth_design -top ring216_atlas -part xck26-sfvc784-2LV-c -mode out_of_context
report_utilization -file [file join $reports_root util_ring216_atlas.rpt]
puts "RING216 ATLAS SYNTH DONE"
