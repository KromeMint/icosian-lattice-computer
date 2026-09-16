source [file join [file dirname [file normalize [info script]]] common.tcl]
set part xck26-sfvc784-2LV-c
puts "PROG: read + OOC synth sieve72_perm_core"
read_verilog -sv [file join $silicon_root rtl sieve72_perm_core.sv]
synth_design -top sieve72_perm_core -part $part -mode out_of_context -flatten_hierarchy rebuilt
report_utilization -file [file join $reports_root sieve72_perm_ooc_util.rpt]
report_utilization
puts "PROG: DONE-PERM-OOC"
