# Five-bell-owed OOC synth: a REAL LUT/FF number on the comparators, on the
# repo's own part, after I quoted "7 bits" for a thing yosys maps to 846 LUT6.
# Also the first Vivado run on golden_verdict_seq and golden_machine_inject.
set ROOT [file normalize [file join [file dirname [info script]] .. .. ..]]
set P xck26-sfvc784-2LV-c
set S $ROOT
set I $S/silicon/coresident/interferometer
set R $I/ooc_reports
file mkdir $R
if {[llength [info commands set_param]]} { catch {set_param general.maxThreads 1} }

proc arm {name top files} {
  global P R
  puts "\n======== ARM $name  top=$top ========"
  create_project -in_memory -part $P
  foreach f $files { read_verilog -sv $f }
  synth_design -top $top -mode out_of_context -flatten_hierarchy none
  set u [report_utilization -return_string]
  set fh [open $R/util_$name.rpt w]; puts $fh $u; close $fh
  foreach line [split $u "\n"] {
    if {[regexp {CLB LUTs|LUT as Logic|LUT as Memory|CLB Registers|Register as Flip Flop|CARRY8|Block RAM Tile|DSPs} $line]} { puts "  $line" }
  }
  close_project
}

arm detect_ref4   detect_ref4         [list $I/detect_ref4.sv]
arm detect_sent2  detect_sent2        [list $I/detect_sent2.sv]
arm verdict_seq   golden_verdict_seq  [list $I/golden_verdict_seq.sv]
puts "\nDONE"
