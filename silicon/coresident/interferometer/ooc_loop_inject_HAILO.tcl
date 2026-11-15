# The BOARD CANDIDATE priced against the baseline already on disk:
#   A  golden_machine_const (silicon/reports/util_carrier_machine16.rpt,
#      02 NOV, xck26, W=16) = 12,863 LUT / 17,404 FF / 240 CARRY8
#   D  loop write + injection mux, load_I RETAINED  -> D-A is the MUX ALONE
#   E  arm D with load_I removed                    -> D-E prices load_I
set ROOT [file normalize [file join [file dirname [info script]] .. .. ..]]
set P xck26-sfvc784-2LV-c
set S $ROOT
set I $S/silicon/coresident/interferometer
set R $I/ooc_reports
file mkdir $R
if {[llength [info commands set_param]]} { catch {set_param general.maxThreads 1} }
set DEPS [list $S/rtl/golden_add.sv $S/rtl/golden_mul.sv $S/rtl/golden_mul_cp.sv $S/rtl/golden_qmul_lc.sv $S/rtl/golden_qmul_rc.sv $S/rtl/golden_norm.sv $S/rtl/golden_norm_full.sv $S/rtl/golden_tick_const.sv]
proc arm {name top files} {
  global P R
  puts "\n======== ARM $name  top=$top ========"
  create_project -in_memory -part $P
  foreach f $files { read_verilog -sv $f }
  synth_design -top $top -mode out_of_context -flatten_hierarchy none -generic W=16
  set u [report_utilization -return_string]
  set fh [open $R/util_$name.rpt w]; puts $fh $u; close $fh
  foreach line [split $u "\n"] {
    if {[regexp {CLB LUTs|LUT as Logic|LUT as Memory|Register as Flip Flop|CARRY8|Block RAM Tile|DSPs} $line]} { puts "  $line" }
  }
  close_project
}
arm D_loopinj golden_machine_inject_loop      [concat $DEPS [list $I/golden_machine_inject_loop.sv]]
arm E_noloadI golden_machine_inject_loop_noli [concat $DEPS [list $I/golden_machine_inject_loop_noli.sv]]
puts "\nDONE"
