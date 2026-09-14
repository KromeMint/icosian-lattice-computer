# Sweep the runtime window on ONE bitstream via the VIO: for each nmax, drive it in, pulse go, poll done,
# read count/chk/ticks. This is the runtime-programmable-window proof -- span is a set/poll loop, not a rebuild.
set scripts_dir [file normalize [file dirname [info script]]]
set silicon_root [file normalize [file join $scripts_dir ..]]
set repo_root [file normalize [file join $silicon_root ..]]
set bit [expr {[info exists ::env(BITF)] ? $::env(BITF) : [file join $silicon_root bitstream sieve_recur_prog.bit]}]
set ltx [expr {[info exists ::env(LTXF)] ? $::env(LTXF) : [file join $silicon_root bitstream sieve_recur_prog.ltx]}]
set csv [expr {[info exists ::env(CSVOUT)] ? $::env(CSVOUT) : [file join $repo_root build silicon sieve_recur_prog_sweep.csv]}]
set windows [expr {[info exists ::env(WINDOWS)] ? $::env(WINDOWS) : {8642 30002 300002 3000002}}]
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

set vio [lindex [get_hw_vios -of_objects $dev -quiet] 0]
if {$vio eq ""} { puts "PROG: NO-VIO (dbg_hub not detected)"; exit 3 }
puts "PROG: VIO DETECTED — probes = [get_hw_probes -of_objects $vio]"

proc pget {vio name} {
    set p [get_hw_probes $name -of_objects $vio -quiet]
    if {$p eq ""} { set p [lindex [lsort [get_hw_probes *$name -of_objects $vio]] 0] }
    return $p
}
set p_nmax  [pget $vio nmax]
set p_go    [pget $vio go]
set p_count [pget $vio count]
set p_chk   [pget $vio chk]
set p_done  [pget $vio done]
set p_ticks [pget $vio ticks]
set_property OUTPUT_VALUE_RADIX UNSIGNED $p_nmax
set_property OUTPUT_VALUE_RADIX UNSIGNED $p_go
set_property INPUT_VALUE_RADIX UNSIGNED $p_count
set_property INPUT_VALUE_RADIX UNSIGNED $p_ticks
set_property INPUT_VALUE_RADIX UNSIGNED $p_done
set_property INPUT_VALUE_RADIX HEX $p_chk

set fh [open $csv w]
puts $fh "nmax,count,chk_hex,ticks"
foreach nmax $windows {
    # re-arm: params in, go low
    set_property OUTPUT_VALUE $nmax $p_nmax
    set_property OUTPUT_VALUE 0     $p_go
    commit_hw_vio [list $p_nmax $p_go]
    after 20
    # start
    set_property OUTPUT_VALUE 1 $p_go
    commit_hw_vio [list $p_go]
    # poll done
    set d 0
    for {set i 0} {$i < 400} {incr i} {
        refresh_hw_vio $vio
        set d [get_property INPUT_VALUE $p_done]
        if {$d == 1} break
        after 25
    }
    set count [get_property INPUT_VALUE $p_count]
    set chk   [get_property INPUT_VALUE $p_chk]
    set ticks [get_property INPUT_VALUE $p_ticks]
    puts "PROG: nmax=$nmax  done=$d  count=$count  chk=0x$chk  ticks=$ticks"
    puts $fh "$nmax,$count,0x$chk,$ticks"
    # drop go -> re-arm (clears done)
    set_property OUTPUT_VALUE 0 $p_go
    commit_hw_vio [list $p_go]
    after 20
}
close $fh
puts "PROG: CAPTURED-CSV $csv"
puts "PROG: DONE-SWEEP"
