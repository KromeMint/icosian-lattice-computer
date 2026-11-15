# Head-to-head: does the payload cell's LUT bill come from ADDRESSING?
# Both arms OOC, same part, same settings. Arm A is the POSITIVE CONTROL:
# it must reproduce the known 14,442 LUT or the comparison is void.
set ROOT [file normalize [file join [file dirname [info script]] .. ..]]
set_param general.maxThreads 1
set part xck26-sfvc784-2LV-c
set rr $ROOT/silicon/reports
set sd $ROOT

proc arm {name top files part rr} {
  puts "\n======== ARM $name  top=$top ========"
  create_project -in_memory -part $part
  foreach f $files { read_verilog -sv $f }
  synth_design -top $top -mode out_of_context -flatten_hierarchy none
  set u [report_utilization -return_string]
  set fh [open $rr/util_addr_$name.rpt w]; puts $fh $u; close $fh
  foreach line [split $u "\n"] {
    if {[regexp {CLB LUTs|LUT as Logic|LUT as Memory|CLB Registers|CARRY8|Block RAM Tile|DSPs} $line]} {
      puts "  $line"
    }
  }
  close_project
}

arm orig     golden_cell6          [list $sd/rtl/golden_seam.sv $sd/rtl/golden_seam_node.sv $sd/sim144/golden_cell6.sv]          $part $rr
arm fixedtap golden_cell6_fixedtap [list $sd/rtl/golden_seam.sv $sd/rtl/golden_seam_node.sv $sd/sim144/golden_cell6_fixedtap.sv] $part $rr
puts "\nDONE"
