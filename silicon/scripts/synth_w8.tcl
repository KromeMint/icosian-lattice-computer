set ROOT [file normalize [file join [file dirname [info script]] .. ..]]
set_param general.maxThreads 1
set rr $ROOT/silicon/reports
set sd $ROOT
proc arm {name top rr sd} {
  puts "\n======== ARM $name  top=$top  W=8 ========"
  create_project -in_memory -part xck26-sfvc784-2LV-c
  read_verilog -sv $sd/rtl/golden_seam.sv
  read_verilog -sv $sd/rtl/golden_seam_node.sv
  read_verilog -sv $sd/sim144/$top.sv
  synth_design -top $top -mode out_of_context -flatten_hierarchy none -generic W=8
  set u [report_utilization -return_string]
  set fh [open $rr/util_w8_$name.rpt w]; puts $fh $u; close $fh
  foreach line [split $u "\n"] {
    if {[regexp {CLB LUTs|LUT as Logic|LUT as Memory|CLB Registers|CARRY8|DSPs} $line]} { puts "  $line" }
  }
  close_project
}
arm shipped golden_cell6          $rr $sd
arm notaddr golden_cell6_circ_obs $rr $sd
puts "W8-DONE"
