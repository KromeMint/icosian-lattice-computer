set here [file normalize [file dirname [info script]]]
source [file join $here .. silicon scripts common.tcl]
set W  [expr {[info exists ::env(GW)]  ? $::env(GW)  : 8}]
set NP [expr {[info exists ::env(GNP)] ? $::env(GNP) : 4}]
read_verilog -sv [list $here/golden_orbit_w.sv]
synth_design -top golden_orbit_tap -part xck26-sfvc784-2LV-c -mode out_of_context \
             -generic W=$W -generic NPAIR=$NP
report_utilization -file [file join $reports_root util_orbw_W${W}_P${NP}.rpt]
puts "ORBW W=$W NPAIR=$NP DONE"
