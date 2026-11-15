set ROOT [file normalize [file join [file dirname [info script]] .. ..]]
set_param general.maxThreads 1
set rr $ROOT/silicon/reports
set sd $ROOT
proc arm {np rr sd} {
  puts "\n======== ring216_magnitude_top  NP=$np ========"
  create_project -in_memory -part xck26-sfvc784-2LV-c
  read_verilog -sv $sd/rtl/golden_mul.sv
  read_verilog -sv $sd/sim144/magnitude_cpu.sv
  read_verilog -sv $sd/sim144/ring216_fwd.sv
  read_verilog -sv $sd/sim144/ring216_inv.sv
  read_verilog -sv $sd/sim144/ring216_magnitude_top.sv
  synth_design -top ring216_magnitude_top -mode out_of_context -flatten_hierarchy none -generic NP=$np
  set u [report_utilization -return_string]
  set fh [open $rr/util_mag216_$np.rpt w]; puts $fh $u; close $fh
  foreach line [split $u "\n"] {
    if {[regexp {CLB LUTs|LUT as Memory|CLB Registers|CARRY8|DSPs|Block RAM Tile} $line]} { puts "  $line" }
  }
  close_project
}
arm 1   $rr $sd
arm 108 $rr $sd
puts "MAG216-DONE"
