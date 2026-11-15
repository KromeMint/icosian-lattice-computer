set ROOT [file normalize [file join [file dirname [info script]] .. ..]]
set_param general.maxThreads 1
set rr $ROOT/silicon/reports
set sd $ROOT
create_project -in_memory -part xck26-sfvc784-2LV-c
read_verilog -sv $sd/rtl/prime_group_tick.sv
foreach c [glob -nocomplain $sd/silicon/coresident/scaling/*.sv] { read_verilog -sv $c }
puts "\n======== scaled_perm_coupled_top  NP=216  (the 216, coupled seam-crossing) ========"
synth_design -top scaled_perm_coupled_top -mode out_of_context -flatten_hierarchy none -generic NP=216
set u [report_utilization -return_string]
set fh [open $rr/util_216_coupled.rpt w]; puts $fh $u; close $fh
foreach line [split $u "\n"] {
  if {[regexp {CLB LUTs|LUT as Logic|LUT as Memory|CLB Registers|CARRY8|DSPs|Block RAM Tile} $line]} { puts "  $line" }
}
puts "216-SYNTH-DONE"
