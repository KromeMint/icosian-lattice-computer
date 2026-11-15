set ROOT [file normalize [file join [file dirname [info script]] .. ..]]
set_param general.maxThreads 1
set rr $ROOT/silicon/reports
set sd $ROOT/silicon/coresident/interferometer
proc arm {name top files rr} {
  puts "\n======== $name  top=$top ========"
  create_project -in_memory -part xck26-sfvc784-2LV-c
  foreach f $files { read_verilog -sv $f }
  synth_design -top $top -mode out_of_context -flatten_hierarchy none
  set u [report_utilization -return_string]
  set fh [open $rr/util_$name.rpt w]; puts $fh $u; close $fh
  foreach line [split $u "\n"] {
    if {[regexp {CLB LUTs|LUT as Logic|LUT as Memory|CLB Registers|CARRY8|DSPs|Block RAM Tile} $line]} { puts "  $line" }
  }
  close_project
}
arm tickcpu1 tick_cpu [list $sd/tick_cpu.sv $sd/perm_inject_arm.sv $sd/lag_barrel.sv $sd/carrier_perm_comb.sv] $rr
arm lagbarrel lag_barrel [list $sd/lag_barrel.sv $sd/carrier_perm_comb.sv] $rr
puts "TICKCPU-DONE"
