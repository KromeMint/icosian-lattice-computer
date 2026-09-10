# Out-of-context synthesis of the permutation CPU.
# Made repository-relative 102325Z SEP 26 (AIO); the staged original carried two
# absolute paths. Note check_repo.py rejects any absolute home path, so a merely
# neutral-looking substitution does not satisfy it -- paths derive from this
# script's own location, as in silicon/scripts/common.tcl.
set here [file normalize [file dirname [info script]]]
set root [file normalize [file join $here ..]]          ;# compiler/perm_cpu
set repo [file normalize [file join $root .. ..]]       ;# repository root

if {[info exists ::env(ICOSIAN_BUILD_ROOT)]} {
    set build [file normalize $::env(ICOSIAN_BUILD_ROOT)]
} else {
    set build [file join $repo build vivado]
}
set dst [file join $build reports]
file mkdir $dst

set part xck26-sfvc784-2LV-c
set proj [file join $build perm_cpu_proj]
file delete -force $proj
create_project perm_cpu $proj -part $part
add_files -norecurse [list [file join $root rtl perm_cpu.sv]]
# $readmemh resolves the .hex tables relative to the Vivado launch cwd. Launch
# from compiler/perm_cpu/tables/, or copy that directory beside the project.
set_property top perm_cpu [current_fileset]
update_compile_order -fileset sources_1
puts "PROG: synth OOC"
synth_design -top perm_cpu -part $part -mode out_of_context
report_utilization -file $dst/util_perm_cpu_synth.rpt
puts "PROG: DONE-SYNTH"
# quick OOC timing: constrain the clock and place/route for an fmax read
create_clock -name clk -period 3.0 [get_ports clk]
opt_design
place_design
route_design
report_timing_summary -file $dst/sta_perm_cpu.rpt -max_paths 5
report_utilization -file $dst/util_perm_cpu_impl.rpt
set wns [get_property SLACK [lindex [get_timing_paths -max_paths 1 -nworst 1 -setup] 0]]
puts "PROG: WNS(setup) = $wns  at 333MHz constraint (3.0ns)"
puts "PROG: DONE-IMPL"
