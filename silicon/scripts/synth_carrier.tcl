set ROOT [file normalize [file join [file dirname [info script]] .. ..]]
set_param general.maxThreads 1
set rr $ROOT/silicon/reports
set sd $ROOT
proc arm {name top files part rr sd W} {
  puts "\n======== $name  top=$top  W=$W ========"
  create_project -in_memory -part $part
  foreach f $files { read_verilog -sv $sd/$f }
  synth_design -top $top -mode out_of_context -flatten_hierarchy none -generic W=$W
  set u [report_utilization -return_string]
  set fh [open $rr/util_carrier_$name.rpt w]; puts $fh $u; close $fh
  foreach line [split $u "\n"] {
    if {[regexp {CLB LUTs|LUT as Logic|LUT as Memory|CLB Registers|CARRY8|DSPs|DSP48E2|Block RAM Tile} $line]} { puts "  $line" }
  }
  close_project
}
set P xck26-sfvc784-2LV-c
set ARITH {rtl/golden_add.sv rtl/golden_mul.sv rtl/golden_mul_cp.sv rtl/golden_qmul_lc.sv rtl/golden_qmul_rc.sv rtl/golden_norm.sv rtl/golden_norm_full.sv rtl/golden_tick_const.sv}
arm machine16 golden_machine_const [concat $ARITH {rtl/golden_machine_const.sv}] $P $rr $sd 16
arm tickconst golden_tick_const    $ARITH                                        $P $rr $sd 16
puts "CARRIER-DONE"
