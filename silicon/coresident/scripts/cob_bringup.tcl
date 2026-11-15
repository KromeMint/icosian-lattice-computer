set ROOT [file normalize [file join [file dirname [info script]] .. .. ..]]
connect
targets
catch {targets -set -filter {name =~ "*PSU*"}}
set psu [glob -nocomplain $::env(HOME)/.cache/cob_proj/cob.gen/sources_1/bd/bd/ip/*/psu_init.tcl]
if {[llength $psu]==0} { puts "PSU_INIT_NOT_FOUND"; disconnect; exit 1 }
puts "PSU_INIT [lindex $psu 0]"
source [lindex $psu 0]
puts "RUN isolation_removal"; if {[catch {psu_ps_pl_isolation_removal} e1]} { puts "ISO_ERR $e1" }
puts "RUN pl_reset_config";   if {[catch {psu_ps_pl_reset_config} e2]} { puts "RST_ERR $e2" }
after 200; mwr -force 0xFF5E00C0 0x01043200; after 100
puts "PL0REF_AFTER [mrd -force -value 0xFF5E00C0]"; puts "BRINGUP-DONE"; disconnect
