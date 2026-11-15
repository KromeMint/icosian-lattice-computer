set ROOT [file normalize [file join [file dirname [info script]] .. ..]]
set_param general.maxThreads 1
set rr $ROOT/silicon/reports
set sd $ROOT
create_project -in_memory -part xck26-sfvc784-2LV-c
read_verilog -sv $sd/rtl/golden_seam.sv
read_verilog -sv $sd/rtl/golden_seam_node.sv
read_verilog -sv $sd/sim144/golden_cell6_circ_obs.sv
synth_design -top golden_cell6_circ_obs -mode out_of_context -flatten_hierarchy none
set u [report_utilization -return_string]
set fh [open $rr/util_circ_obs.rpt w]; puts $fh $u; close $fh
set h [report_utilization -hierarchical -return_string]
set fh2 [open $rr/util_circ_obs_hier.rpt w]; puts $fh2 $h; close $fh2
puts "======== circ_obs ========"
foreach line [split $u "\n"] {
  if {[regexp {CLB LUTs|LUT as Logic|LUT as Memory|CLB Registers|CARRY8|Block RAM Tile|DSPs} $line]} { puts "  $line" }
}
puts "CIRCOBS-DONE"
