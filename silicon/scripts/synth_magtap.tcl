set ROOT [file normalize [file join [file dirname [info script]] .. ..]]
set_param general.maxThreads 1
set rr $ROOT/silicon/reports
set sd $ROOT
proc arm {name top extra} {
  global rr sd
  puts "\n======== $name ========"
  create_project -in_memory -part xck26-sfvc784-2LV-c
  read_verilog -sv $sd/rtl/golden_mul.sv
  read_verilog -sv $sd/sim144/magnitude_cpu.sv
  read_verilog -sv $sd/sim144/magnitude_tap.sv
  eval synth_design -top $top -mode out_of_context -flatten_hierarchy none $extra
  set u [report_utilization -return_string]
  set fh [open $rr/util_$name.rpt w]; puts $fh $u; close $fh
  foreach line [split $u "\n"] {
    if {[regexp {CLB LUTs|LUT as Memory|CLB Registers|CARRY8|DSPs} $line]} { puts "  $line" }
  }
  close_project
}
arm magtap_NI0   magnitude_tap {-generic NI=0}
arm magtap_NI58  magnitude_tap {-generic NI=58}
arm mag_dialable magnitude_cpu {}
puts "MAGTAP-DONE"
