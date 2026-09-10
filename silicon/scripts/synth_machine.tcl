# Host-side synth check: does the value-exact DUT build for the real part?
source [file join [file dirname [file normalize [info script]]] common.tcl]
set part xck26-sfvc784-2LV-c
read_verilog -sv [list \
  $repo_root/rtl/golden_add.sv $repo_root/rtl/golden_mul.sv \
  $repo_root/rtl/golden_qmul.sv $repo_root/rtl/golden_norm.sv \
  $repo_root/rtl/golden_norm_full.sv $repo_root/rtl/golden_tick.sv \
  $repo_root/rtl/golden_machine.sv]
synth_design -top golden_machine -part $part
puts "==== UTILIZATION golden_machine (W=16) on $part ===="
report_utilization
