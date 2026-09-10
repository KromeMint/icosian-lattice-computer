set scripts_dir [file normalize [file dirname [info script]]]
connect
targets
catch {targets -set -filter {name =~ "*PSU*"}}
puts "SEL [targets]"
set psu_init [expr {[info exists ::env(PSU_INIT)] ? $::env(PSU_INIT) : [file join $scripts_dir .. psu psu_init.tcl]}]
source $psu_init
puts "RUN isolation_removal"
if {[catch {psu_ps_pl_isolation_removal} e1]} { puts "ISO_ERR $e1" }
puts "RUN pl_reset_config"
if {[catch {psu_ps_pl_reset_config} e2]} { puts "RST_ERR $e2" }
after 200
mwr -force 0xFF5E00C0 0x01043200
after 100
set c [mrd -force -value 0xFF5E00C0]
puts "PL0REF_AFTER $c"
puts "BRINGUP-DONE"
disconnect
