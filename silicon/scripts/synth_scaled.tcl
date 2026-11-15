set ROOT [file normalize [file join [file dirname [info script]] .. ..]]
set_param general.maxThreads 1
set rr $ROOT/silicon/reports
set sd $ROOT
proc arm {np files rr sd} {
  puts "\n======== scaled_perm NP=$np ========"
  create_project -in_memory -part xck26-sfvc784-2LV-c
  foreach f $files { read_verilog -sv $sd/$f }
  synth_design -top scaled_perm_top -mode out_of_context -flatten_hierarchy none -generic NP=$np
  set u [report_utilization -return_string]
  set fh [open $rr/util_scaled_$np.rpt w]; puts $fh $u; close $fh
  foreach line [split $u "\n"] {
    if {[regexp {CLB LUTs|LUT as Logic|CLB Registers|CARRY8|DSPs|Block RAM Tile} $line]} { puts "  $line" }
  }
  close_project
}
set F {}
lappend F rtl/prime_group_tick.sv
foreach c [glob -nocomplain $sd/silicon/coresident/scaling/*.sv] { lappend F [string map [list $sd/ ""] $c] }
puts "files: $F"
arm 1  $F $rr $sd
arm 12 $F $rr $sd
puts "SCALED-DONE"
