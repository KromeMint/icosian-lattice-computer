set ROOT [file normalize [file join [file dirname [info script]] ..]]
source $ROOT/silicon/scripts/common.tcl
read_verilog -sv $ROOT/silicon/rtl/sieve_enum_core.sv
synth_design -top sieve_enum_core -part xck26-sfvc784-2LV-c -mode out_of_context
report_utilization -file [file join $reports_root util_enum_base.rpt]
puts "ENUM BASE DONE"
