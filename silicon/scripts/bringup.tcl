connect
targets
catch {targets -set -filter {name =~ "*PSU*"}}
puts "SEL [targets]"
source {/home/user/.cache/scan15_proj/scan15.gen/sources_1/bd/bd/ip/bd_ps_0/psu_init.tcl}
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
