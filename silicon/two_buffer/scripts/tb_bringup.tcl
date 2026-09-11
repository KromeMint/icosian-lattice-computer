# Made repository-relative 112035Z SEP 26 (AIO). The run-folder original carried absolute
# paths to a Desktop run folder, the repo rtl/ and ~/.cache. Note that substituting a
# neutral home directory is NOT sufficient -- scripts/check_repo.py rejects any absolute
# home path, including one written inside a comment. Paths derive from this script's own
# location instead.
set here [file normalize [file dirname [info script]]]
set root [file normalize [file join $here ..]]        ;# silicon/two_buffer
set repo [file normalize [file join $root .. ..]]     ;# repository root
if {[info exists ::env(ICOSIAN_BUILD_ROOT)]} {
    set build [file normalize $::env(ICOSIAN_BUILD_ROOT)]
} else {
    set build [file join $repo build vivado]
}
file mkdir $build
# PS-PL isolation removal + slow PL clock for the two_buffer project (Vivado xsdb).
connect
targets
catch {targets -set -filter {name =~ "*PSU*"}}
puts "SEL [targets]"
set psu [glob -nocomplain [file join $build two_buffer_proj tb.gen sources_1 bd bd ip * psu_init.tcl]]
if {[llength $psu] == 0} { puts "PSU_INIT_NOT_FOUND"; disconnect; exit 1 }
puts "PSU_INIT [lindex $psu 0]"
source [lindex $psu 0]
puts "RUN isolation_removal"
if {[catch {psu_ps_pl_isolation_removal} e1]} { puts "ISO_ERR $e1" }
puts "RUN pl_reset_config"
if {[catch {psu_ps_pl_reset_config} e2]} { puts "RST_ERR $e2" }
after 200
mwr -force 0xFF5E00C0 0x01043200
after 100
puts "PL0REF_AFTER [mrd -force -value 0xFF5E00C0]"
puts "BRINGUP-DONE"
disconnect
