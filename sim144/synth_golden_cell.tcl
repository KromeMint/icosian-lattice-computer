# OOC synthesis of ONE golden 6-plate cell at a given W, to replace my sizing ESTIMATE
# with a measurement. Expect 0 DSP: golden_seam is shifts and adds, and golden_mul.sv
# (four integer `*`) is deliberately NOT instantiated. DSP > 0 means the build is wrong.
set here [file normalize [file dirname [info script]]]
source [file join $here .. silicon scripts common.tcl]
set W [expr {[info exists ::env(GW)] ? $::env(GW) : 16}]
set part xck26-sfvc784-2LV-c
read_verilog -sv [list $here/golden_cell6.sv \
                       [file join $here .. rtl golden_seam_node.sv] \
                       [file join $here .. rtl golden_seam.sv]]
synth_design -top golden_cell6 -part $part -mode out_of_context -generic W=$W
set rpt [file join $reports_root util_golden_cell_W$W.rpt]
report_utilization -file $rpt
puts "GOLDEN CELL W=$W DONE -> $rpt"
