set here [file normalize [file dirname [info script]]]
source [file join $here .. silicon scripts common.tcl]
set W [expr {[info exists ::env(GW)]  ? $::env(GW)  : 8}]
set P [expr {[info exists ::env(GNP)] ? $::env(GNP) : 1}]
set L [expr {[info exists ::env(GL)]  ? $::env(GL)  : 16}]
read_verilog -sv [list $here/golden216_ai_cell.sv $here/golden216_cell.sv \
                       $here/golden_seam_n.sv $here/golden_wmul.sv]
synth_design -top golden216_ai_cell -part xck26-sfvc784-2LV-c -mode out_of_context \
             -generic W=$W -generic NPAIR=$P -generic NLANE=$L
report_utilization -file [file join $reports_root util_ai_W${W}_P${P}_L${L}.rpt]
puts "AI W=$W NPAIR=$P NLANE=$L DONE"
