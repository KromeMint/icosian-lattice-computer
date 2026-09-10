# Out-of-context synthesis of the exact Q(sqrt5) ledger solver.
#
# Made repository-relative 102315Z SEP 26 (AIO). The staged original carried two
# absolute paths (a Desktop run folder and ~/.cache). Substituting a neutral home
# directory for the real one is cosmetic only -- scripts/check_repo.py still
# rejects any absolute home path, and it did reject this file on the first
# attempt. Paths are derived from the script's own location instead, the same
# convention as silicon/scripts/common.tcl.
set here [file normalize [file dirname [info script]]]
set root [file normalize [file join $here ..]]          ;# compiler/exact_solver
set repo [file normalize [file join $root .. ..]]       ;# repository root

if {[info exists ::env(ICOSIAN_BUILD_ROOT)]} {
    set build [file normalize $::env(ICOSIAN_BUILD_ROOT)]
} else {
    set build [file join $repo build vivado]
}
set reports [file join $build reports]
file mkdir $reports

set part xck26-sfvc784-2LV-c
set proj [file join $build solver_proj]
set rtl  [file join $root rtl]

file delete -force $proj
create_project solver $proj -part $part
add_files -norecurse [list [file join $rtl isqrt.sv] [file join $rtl exact_solver.sv]]
set_property top exact_solver [current_fileset]
synth_design -top exact_solver -part $part -mode out_of_context
report_utilization -file [file join $reports util_solver_synth.rpt]
puts "PROG: DONE-SYNTH"
create_clock -name vclk -period 5.0 [get_ports p*]
opt_design
report_utilization -file [file join $reports util_solver_synth2.rpt]
puts "PROG: DONE"
