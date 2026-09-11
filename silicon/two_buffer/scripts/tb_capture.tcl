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
# Program the two-buffer controller bitstream over JTAG and capture the ILA -> CSV.
# Run AFTER tb_bringup.tcl (isolation removal).
set dst $build
set bit $dst/two_buffer.bit
set ltx $dst/two_buffer.ltx
set csv $dst/capture_tb.csv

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
puts "PROG: programming two_buffer.bit"
program_hw_devices $dev
refresh_hw_device $dev
set ilas [get_hw_ilas -of_objects $dev -quiet]
puts "PROG: ILAs = $ilas"
if {$ilas eq ""} { puts "PROG: NO-ILA (dbg_hub not detected)"; exit 1 }
set ila [lindex $ilas 0]
puts "PROG: probes = [get_hw_probes -of_objects $ila]"
set_property CONTROL.TRIGGER_POSITION 0 $ila
run_hw_ila -trigger_now $ila
wait_on_hw_ila $ila
write_hw_ila_data -force -csv_file $csv [upload_hw_ila_data $ila]
puts "PROG: CAPTURED-CSV $csv"
puts "PROG: DONE-CAPTURE"
