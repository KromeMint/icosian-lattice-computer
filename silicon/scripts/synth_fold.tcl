set ROOT [file normalize [file join [file dirname [info script]] .. ..]]
set_param general.maxThreads 1
set rr $ROOT/silicon/reports
set sd $ROOT
proc arm {name top files part rr sd} {
  puts "\n======== $name  top=$top ========"
  create_project -in_memory -part $part
  foreach f $files { read_verilog -sv $sd/$f }
  synth_design -top $top -mode out_of_context -flatten_hierarchy none -generic W=16
  set u [report_utilization -return_string]
  set fh [open $rr/util_fold_$name.rpt w]; puts $fh $u; close $fh
  foreach line [split $u "\n"] {
    if {[regexp {CLB LUTs|LUT as Logic|CLB Registers|CARRY8|DSPs|DSP48E2} $line]} { puts "  $line" }
  }
  close_project
}
set P xck26-sfvc784-2LV-c
arm constfold golden_qmul_lc {rtl/golden_add.sv rtl/golden_mul_cp.sv rtl/golden_qmul_lc.sv} $P $rr $sd
arm variable  golden_qmul    {rtl/golden_add.sv rtl/golden_mul.sv rtl/golden_qmul.sv}       $P $rr $sd
puts "FOLD-DONE"
