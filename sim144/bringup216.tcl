# xsdb bring-up for the 216 build. Same sequence as silicon/reg_cpu/scripts/rc2_bringup.tcl:
# remove PS-PL isolation, configure the PL reference clock, then disconnect.
# Run with:  xsdb -interactive bringup216.tcl    (needs the board attached)
set here [file normalize [file dirname [info script]]]
set repo [file normalize [file join $here ..]]
if {[info exists ::env(ICOSIAN_BUILD_ROOT)]} {
    set build [file normalize $::env(ICOSIAN_BUILD_ROOT)]
} else { set build [file join $repo build vivado] }
connect
targets
catch {targets -set -filter {name =~ "*PSU*"}}
puts "SEL [targets]"
set psu [glob -nocomplain [file join $build icosian216_proj ico216.gen sources_1 bd bd ip * psu_init.tcl]]
if {[llength $psu] == 0} { puts "PSU_INIT_NOT_FOUND"; disconnect; exit 1 }
puts "PSU_INIT [lindex $psu 0]"
source [lindex $psu 0]
puts "RUN isolation_removal"; if {[catch {psu_ps_pl_isolation_removal} e1]} { puts "ISO_ERR $e1" }
puts "RUN pl_reset_config";   if {[catch {psu_ps_pl_reset_config} e2]} { puts "RST_ERR $e2" }
after 200
mwr -force 0xFF5E00C0 0x01043200
after 100
puts "PL0REF_AFTER [mrd -force -value 0xFF5E00C0]"
puts "BRINGUP-DONE"
disconnect
