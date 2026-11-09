read_verilog -sv {zorbit_t.sv zpairform.sv zpair8.sv ztick8.sv ztick8_inv.sv
                  ../../../../rtl/golden_mul_cp.sv}
synth_design -top zorbit_t -part xck26-sfvc784-2LV-c -mode out_of_context -no_srlextract -max_dsp 0
foreach T {2.000 3.000 4.000 4.500 5.000} {
  create_clock -name clk -period $T [get_ports clk]
  set s [get_property SLACK [get_timing_paths -max_paths 1 -nworst 1 -delay_type max]]
  puts "FMAX period=$T slack=$s fmax_implied=[format %.1f [expr {1000.0/($T - $s)}]]"
}
