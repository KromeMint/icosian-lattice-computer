set ROOT [file normalize [file join [file dirname [info script]] .. ..]]
set_param general.maxThreads 1
set rr $ROOT/silicon/reports
set sd $ROOT
create_project -in_memory -part xck26-sfvc784-2LV-c
read_verilog -sv $sd/rtl/golden_seam.sv
read_verilog -sv $sd/rtl/golden_seam_node.sv
read_verilog -sv $sd/sim144/golden_cell6_circ_obs.sv
read_verilog -sv $sd/sim144/payload_multi_na.sv
synth_design -top payload_multi_na -mode out_of_context -flatten_hierarchy none -generic NCELL=6 -generic W=8
set u [report_utilization -return_string]
set fh [open $rr/util_pmna6.rpt w]; puts $fh $u; close $fh
puts "======== payload_multi_na NCELL=6 W=8 ========"
foreach line [split $u "\n"] {
  if {[regexp {CLB LUTs|LUT as Logic|LUT as Memory|CLB Registers|CARRY8|DSPs} $line]} { puts "  $line" }
}
puts "PMNA-DONE"
