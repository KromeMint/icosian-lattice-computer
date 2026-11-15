set ROOT [file normalize [file join [file dirname [info script]] .. ..]]
set_param general.maxThreads 1
set part xck26-sfvc784-2LV-c
set rr $ROOT/silicon/reports
set sd $ROOT
proc arm {name top part rr sd} {
  puts "\n======== ARM $name  top=$top ========"
  create_project -in_memory -part $part
  read_verilog -sv $sd/sim144/node216_fwd.sv
  read_verilog -sv $sd/sim144/addr_arms.sv
  synth_design -top $top -mode out_of_context -flatten_hierarchy none -generic NP=36
  set u [report_utilization -return_string]
  set fh [open $rr/util_iso_$name.rpt w]; puts $fh $u; close $fh
  foreach line [split $u "\n"] {
    if {[regexp {CLB LUTs|LUT as Logic|LUT as Memory|CLB Registers|CARRY8|Block RAM Tile|DSPs} $line]} { puts "  $line" }
  }
  close_project
}
arm fixed36    addr_arm_fixed    $part $rr $sd
arm variable36 addr_arm_variable $part $rr $sd
puts "DONE-ISO"
