set here [file normalize [file dirname [info script]]]
source [file join $here .. silicon scripts common.tcl]
set W [expr {[info exists ::env(GW)] ? $::env(GW) : 8}]
set P [expr {[info exists ::env(GNP)] ? $::env(GNP) : 1}]
read_verilog -sv [list $here/golden216_cell.sv $here/golden_seam_n.sv]
synth_design -top golden216_cell -part xck26-sfvc784-2LV-c -mode out_of_context \
             -generic W=$W -generic NPAIR=$P
report_utilization -file [file join $reports_root util_g216cell_W${W}_P${P}.rpt]
puts "G216CELL W=$W NPAIR=$P DONE"
