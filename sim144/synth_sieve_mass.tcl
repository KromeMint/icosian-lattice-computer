set ROOT [file normalize [file join [file dirname [info script]] ..]]
source $ROOT/silicon/scripts/common.tcl
cd $ROOT/sim144
read_verilog -sv $ROOT/sim144/sieve_mass.sv
synth_design -top sieve_mass -part xck26-sfvc784-2LV-c -mode out_of_context
report_utilization -file [file join $reports_root util_sieve_mass.rpt]
puts "SIEVE_MASS SYNTH DONE"
