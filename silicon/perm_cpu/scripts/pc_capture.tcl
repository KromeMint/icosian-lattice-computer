# Made repository-relative 112122Z SEP 26 (AIO). The run-folder original carried
# absolute paths to a Desktop run folder, the repo tree and ~/.cache. check_repo.py
# rejects any absolute home path, including one written inside a comment.
set here [file normalize [file dirname [info script]]]
set root [file normalize [file join $here ..]]        ;# silicon/perm_cpu
set repo [file normalize [file join $root .. ..]]     ;# repository root
if {[info exists ::env(ICOSIAN_BUILD_ROOT)]} {
    set build [file normalize $::env(ICOSIAN_BUILD_ROOT)]
} else {
    set build [file join $repo build vivado]
}
file mkdir $build
# Program perm_cpu.bit over JTAG and capture the ILA -> CSV. Run AFTER pc_bringup.tcl.
set dst $build
open_hw_manager
connect_hw_server
open_hw_target
set_property PARAM.FREQUENCY 1000000 [current_hw_target]
set dev ""
foreach d [get_hw_devices] { if {[string match -nocase *zu* $d] || [string match -nocase *ck26* $d]} {set dev $d} }
if {$dev eq ""} {set dev [lindex [get_hw_devices] end]}
current_hw_device $dev
refresh_hw_device -update_hw_probes false $dev
set_property PROGRAM.FILE $dst/perm_cpu.bit $dev
set_property PROBES.FILE  $dst/perm_cpu.ltx $dev
puts "PROG: programming perm_cpu.bit"
program_hw_devices $dev
refresh_hw_device $dev
set ilas [get_hw_ilas -of_objects $dev -quiet]
puts "PROG: ILAs = $ilas"
if {$ilas eq ""} { puts "PROG: NO-ILA"; exit 1 }
set ila [lindex $ilas 0]
puts "PROG: probes = [get_hw_probes -of_objects $ila]"
set_property CONTROL.TRIGGER_POSITION 0 $ila
run_hw_ila -trigger_now $ila
wait_on_hw_ila $ila
write_hw_ila_data -force -csv_file $dst/capture_pc.csv [upload_hw_ila_data $ila]
puts "PROG: CAPTURED-CSV $dst/capture_pc.csv"
puts "PROG: DONE-CAPTURE"
