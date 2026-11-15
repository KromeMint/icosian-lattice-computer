set here [file normalize [file dirname [info script]]]
source [file join $here .. silicon scripts common.tcl]
set W [expr {[info exists ::env(GW)] ? $::env(GW) : 8}]
read_verilog -sv [list $here/golden_orbit_tap.sv \
                       [file join $here .. rtl golden_seam_node.sv] \
                       [file join $here .. rtl golden_seam.sv]]
synth_design -top golden_orbit_tap -part xck26-sfvc784-2LV-c -mode out_of_context -generic W=$W
report_utilization -file [file join $reports_root util_golden_orbit_tap_W$W.rpt]
puts "ORBIT-TAP W=$W DONE"
