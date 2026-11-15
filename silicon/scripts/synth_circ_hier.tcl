set ROOT [file normalize [file join [file dirname [info script]] .. ..]]
set_param general.maxThreads 1
set rr $ROOT/silicon/reports
set sd $ROOT
create_project -in_memory -part xck26-sfvc784-2LV-c
read_verilog -sv $sd/rtl/golden_seam.sv
read_verilog -sv $sd/rtl/golden_seam_node.sv
read_verilog -sv $sd/sim144/golden_cell6_circ.sv
synth_design -top golden_cell6_circ -mode out_of_context -flatten_hierarchy none
set h [report_utilization -hierarchical -return_string]
set fh [open $rr/util_circ_hier.rpt w]; puts $fh $h; close $fh
puts "HIER-DONE"
