set ROOT [file normalize [file join [file dirname [info script]] .. ..]]
set_param general.maxThreads 1
set rr $ROOT/silicon/reports
set bd $ROOT/build/ring216
create_project -in_memory -part xck26-sfvc784-2LV-c
read_verilog -sv $bd/coupled_ring_fwd.sv
read_verilog -sv $bd/coupled_ring_inv.sv
read_verilog -sv $bd/ring216_verdict_top.sv
puts "\n======== THE 216, NARROW VERDICT  (108 fwd + 108 inv, coupled, 4 Q8 taps) ========"
synth_design -top ring216_verdict_top -mode out_of_context -flatten_hierarchy none
set u [report_utilization -return_string]
set fh [open $rr/util_216_verdict.rpt w]; puts $fh $u; close $fh
foreach line [split $u "\n"] {
  if {[regexp {CLB LUTs|LUT as Logic|LUT as Memory|CLB Registers|CARRY8|DSPs|Block RAM Tile} $line]} { puts "  $line" }
}
puts "216V-DONE"
