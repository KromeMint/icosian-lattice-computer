set silicon_root [file normalize [file join [file dirname [info script]] ..]]
set repo_root [file normalize [file join $silicon_root ..]]
set csv [expr {[info exists ::env(CSVOUT)] ? $::env(CSVOUT) : [file join $repo_root build silicon sieve72_recap.csv]}]
open_hw_manager
connect_hw_server
open_hw_target
set_property PARAM.FREQUENCY 1000000 [current_hw_target]
set dev ""
foreach d [get_hw_devices] { if {[string match -nocase *zu* $d] || [string match -nocase *ck26* $d]} {set dev $d} }
if {$dev eq ""} {set dev [lindex [get_hw_devices] end]}
current_hw_device $dev
refresh_hw_device $dev
set ilas [get_hw_ilas -of_objects $dev -quiet]
if {$ilas eq ""} { puts "PROG: NO-ILA"; exit 3 }
set ila [lindex $ilas 0]
set_property CONTROL.TRIGGER_POSITION 0 $ila
run_hw_ila -trigger_now $ila
wait_on_hw_ila $ila
write_hw_ila_data -force -csv_file $csv [upload_hw_ila_data $ila]
puts "PROG: RECAP-CSV $csv"
