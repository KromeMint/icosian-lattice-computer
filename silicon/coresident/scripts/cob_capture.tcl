set ROOT [file normalize [file join [file dirname [info script]] .. .. ..]]
set dst $::env(HOME)/Desktop/KV260-scan15/runs/coresident-both
open_hw_manager; connect_hw_server; open_hw_target
set_property PARAM.FREQUENCY 1000000 [current_hw_target]
set dev ""
foreach d [get_hw_devices] { if {[string match -nocase *zu* $d] || [string match -nocase *ck26* $d]} {set dev $d} }
if {$dev eq ""} {set dev [lindex [get_hw_devices] end]}
current_hw_device $dev
refresh_hw_device -update_hw_probes false $dev
set_property PROGRAM.FILE $dst/coresident_both.bit $dev
set_property PROBES.FILE  $dst/coresident_both.ltx $dev
puts "PROG: programming coresident_both.bit"; program_hw_devices $dev; refresh_hw_device $dev
set ilas [get_hw_ilas -of_objects $dev -quiet]; puts "PROG: ILAs = $ilas"
if {$ilas eq ""} { puts "PROG: NO-ILA"; exit 1 }
set ila [lindex $ilas 0]; puts "PROG: probes = [get_hw_probes -of_objects $ila]"
set_property CONTROL.TRIGGER_POSITION 0 $ila
run_hw_ila -trigger_now $ila; wait_on_hw_ila $ila
write_hw_ila_data -force -csv_file $dst/capture_cob.csv [upload_hw_ila_data $ila]
puts "PROG: CAPTURED-CSV $dst/capture_cob.csv"; puts "PROG: DONE-CAPTURE"
