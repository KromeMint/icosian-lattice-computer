# Host-side synth check: does the value-exact DUT build for the real part?
set part xck26-sfvc784-2LV-c
read_verilog -sv {
  rtl/golden_add.sv rtl/golden_mul.sv rtl/golden_qmul.sv
  rtl/golden_norm.sv rtl/golden_norm_full.sv rtl/golden_tick.sv
  rtl/golden_machine.sv
}
synth_design -top golden_machine -part $part
puts "==== UTILIZATION golden_machine (W=16) on $part ===="
report_utilization
