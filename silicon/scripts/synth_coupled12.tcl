set ROOT [file normalize [file join [file dirname [info script]] .. ..]]
set_param general.maxThreads 1
set rr $ROOT/silicon/reports
set sd $ROOT
proc arm {name top np rr sd} {
  puts "\n======== $name  top=$top NP=$np ========"
  create_project -in_memory -part xck26-sfvc784-2LV-c
  read_verilog -sv $sd/rtl/prime_group_tick.sv
  foreach c [glob -nocomplain $sd/silicon/coresident/scaling/*.sv] { read_verilog -sv $c }
  synth_design -top $top -mode out_of_context -flatten_hierarchy none -generic NP=$np
  set u [report_utilization -return_string]
  set fh [open $rr/util_cpl_$name.rpt w]; puts $fh $u; close $fh
  foreach line [split $u "\n"] {
    if {[regexp {CLB LUTs|CLB Registers|CARRY8|DSPs} $line]} { puts "  $line" }
  }
  close_project
}
arm indep12 scaled_perm_top         12 $rr $sd
arm cpl12   scaled_perm_coupled_top 12 $rr $sd
puts "CPL-DONE"
