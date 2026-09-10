set scripts_dir [file normalize [file dirname [info script]]]
set silicon_root [file normalize [file join $scripts_dir ..]]
set repo_root [file normalize [file join $silicon_root ..]]
set bit [expr {[info exists ::env(BITF)] ? $::env(BITF) : [file join $silicon_root bitstream scan15.bit]}]
set ltx [expr {[info exists ::env(LTXF)] ? $::env(LTXF) : [file join $silicon_root bitstream scan15.ltx]}]
set csv [expr {[info exists ::env(CSVOUT)] ? $::env(CSVOUT) : [file join $repo_root build silicon scan15_capture.csv]}]
file mkdir [file dirname $csv]

open_hw_manager
connect_hw_server
open_hw_target
set_property PARAM.FREQUENCY 1000000 [current_hw_target]
puts "PROG: JTAG TCK = [get_property PARAM.FREQUENCY [current_hw_target]]"
set dev ""
foreach d [get_hw_devices] { if {[string match -nocase *zu* $d] || [string match -nocase *ck26* $d]} {set dev $d} }
if {$dev eq ""} {set dev [lindex [get_hw_devices] end]}
current_hw_device $dev
refresh_hw_device -update_hw_probes false $dev
set_property PROGRAM.FILE $bit $dev
set_property PROBES.FILE  $ltx $dev
puts "PROG: programming @ slow clock"
program_hw_devices $dev
refresh_hw_device $dev
set ilas [get_hw_ilas -of_objects $dev -quiet]
puts "PROG: ILAs = $ilas"
if {$ilas eq ""} { puts "PROG: NO-ILA (dbg_hub still not detected)"; exit 3 }
set ila [lindex $ilas 0]
puts "PROG: ILA DETECTED — probes = [get_hw_probes -of_objects $ila]"
set_property CONTROL.TRIGGER_POSITION 0 $ila
run_hw_ila -trigger_now $ila
wait_on_hw_ila $ila
set d [upload_hw_ila_data $ila]
write_hw_ila_data -force -csv_file $csv $d
puts "PROG: CAPTURED-CSV $csv"
puts "PROG: DONE-CAPTURE"
