# Program the 216 bitstream and capture every cell the console asks for.
# Run with:  vivado -mode batch -source capture216.tcl   (needs the board attached)
# CELLS env selects which cells to capture; default is all 36, which reaches all 216 plates.
set here [file normalize [file dirname [info script]]]
set repo [file normalize [file join $here ..]]
if {[info exists ::env(ICOSIAN_BUILD_ROOT)]} {
    set build [file normalize $::env(ICOSIAN_BUILD_ROOT)]
} else { set build [file join $repo build vivado] }
set proj [file join $build icosian216_proj]
set out  [file join $here captures]
file mkdir $out
set cells [expr {[info exists ::env(CELLS)] ? $::env(CELLS) : "all"}]
if {$cells eq "all"} { set cells {} ; for {set i 0} {$i < 36} {incr i} { lappend cells $i } }

open_hw_manager; connect_hw_server; open_hw_target
set_property PARAM.FREQUENCY 1000000 [current_hw_target]
set dev ""
foreach d [get_hw_devices] {
    if {[string match -nocase *zu* $d] || [string match -nocase *ck26* $d]} { set dev $d }
}
if {$dev eq ""} { set dev [lindex [get_hw_devices] end] }
current_hw_device $dev
refresh_hw_device -update_hw_probes false $dev
set_property PROGRAM.FILE $proj/icosian216.bit $dev
set_property PROBES.FILE  $proj/icosian216.ltx $dev
puts "PROG: programming icosian216.bit"
program_hw_devices $dev
refresh_hw_device $dev

set ila [lindex [get_hw_ilas -of_objects $dev -quiet] 0]
set vio [lindex [get_hw_vios -of_objects $dev -quiet] 0]
if {$ila eq "" || $vio eq ""} { puts "PROG: MISSING-DEBUG-CORE ila=$ila vio=$vio"; exit 1 }
set p_cell [get_hw_probes -of_objects $vio *vio_cell*]
set p_go   [get_hw_probes -of_objects $vio *vio_go*]
set p_eq   [get_hw_probes -of_objects $vio *eq*]
set p_nz   [get_hw_probes -of_objects $vio *nz*]

foreach c $cells {
    puts "PROG: ---- cell $c ----"
    set_property OUTPUT_VALUE 0 $p_go;   commit_hw_vio $p_go
    set_property OUTPUT_VALUE $c $p_cell; commit_hw_vio $p_cell
    # trigger on the first sample of the first sweep: tick==0 and idx==0
    set_property CONTROL.TRIGGER_POSITION 0 $ila
    set_property CONTROL.TRIGGER_MODE BASIC_ONLY $ila
    set tp_idx  [get_hw_probes -of_objects $ila *probe1*]
    set tp_tick [get_hw_probes -of_objects $ila *probe2*]
    set_property TRIGGER_COMPARE_VALUE eq10'd0 $tp_idx
    set_property TRIGGER_COMPARE_VALUE eq6'd0  $tp_tick
    run_hw_ila $ila
    set_property OUTPUT_VALUE 1 $p_go; commit_hw_vio $p_go
    wait_on_hw_ila -timeout 30 $ila
    write_hw_ila_data -force -csv_file [file join $out cap_cell$c.csv] [upload_hw_ila_data $ila]
    refresh_hw_vio $vio
    puts "PROG: cell $c  eq=[get_property INPUT_VALUE $p_eq]  nz=[get_property INPUT_VALUE $p_nz]  csv=cap_cell$c.csv"
}
puts "PROG: DONE-CAPTURE  $out"
