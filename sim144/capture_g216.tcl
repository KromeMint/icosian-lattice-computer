# Program golden216.bit and capture every cell. Needs the board attached.
#   vivado -mode batch -source capture_g216.tcl      (CELLS=0,5,17 to subset)
set here [file normalize [file dirname [info script]]]
set repo [file normalize [file join $here ..]]
if {[info exists ::env(ICOSIAN_BUILD_ROOT)]} {
    set build [file normalize $::env(ICOSIAN_BUILD_ROOT)]
} else { set build [file join $repo build vivado] }
set proj [file join $build golden216_proj]
set out  [file join $here captures_g216]
file mkdir $out
set cells [expr {[info exists ::env(CELLS)] ? [split $::env(CELLS) ,] : {}}]
if {[llength $cells] == 0} { for {set i 0} {$i < 36} {incr i} { lappend cells $i } }

open_hw_manager; connect_hw_server; open_hw_target
set_property PARAM.FREQUENCY 1000000 [current_hw_target]
set dev ""
foreach d [get_hw_devices] {
    if {[string match -nocase *zu* $d] || [string match -nocase *ck26* $d]} { set dev $d }
}
if {$dev eq ""} { set dev [lindex [get_hw_devices] end] }
current_hw_device $dev
refresh_hw_device -update_hw_probes false $dev
set_property PROGRAM.FILE $proj/golden216.bit $dev
set_property PROBES.FILE  $proj/golden216.ltx $dev
puts "PROG: programming golden216.bit"
program_hw_devices $dev
refresh_hw_device $dev
set ila [lindex [get_hw_ilas -of_objects $dev -quiet] 0]
set vio [lindex [get_hw_vios -of_objects $dev -quiet] 0]
if {$ila eq "" || $vio eq ""} { puts "PROG: MISSING-DEBUG-CORE ila=$ila vio=$vio"; exit 1 }
set p_cell [get_hw_probes -of_objects $vio *vio_cell*]
set p_go   [get_hw_probes -of_objects $vio *vio_go*]
set p_ovf  [get_hw_probes -of_objects $vio *ovf*]
foreach c $cells {
    set_property OUTPUT_VALUE 0 $p_go;    commit_hw_vio $p_go
    set_property OUTPUT_VALUE $c $p_cell; commit_hw_vio $p_cell
    set_property CONTROL.TRIGGER_POSITION 0 $ila
    run_hw_ila -trigger_now $ila
    set_property OUTPUT_VALUE 1 $p_go; commit_hw_vio $p_go
    wait_on_hw_ila -timeout 30 $ila
    write_hw_ila_data -force -csv_file [file join $out g216_cell$c.csv] [upload_hw_ila_data $ila]
    refresh_hw_vio $vio
    puts "PROG: cell $c  ovf=[get_property INPUT_VALUE $p_ovf]  csv=g216_cell$c.csv"
}
puts "PROG: DONE-CAPTURE $out"
