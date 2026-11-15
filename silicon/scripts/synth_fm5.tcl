set ROOT [file normalize [file join [file dirname [info script]] .. ..]]
set_param general.maxThreads 1
set rr $ROOT/silicon/reports
set sd $ROOT
create_project -in_memory -part xck26-sfvc784-2LV-c
foreach f {rtl/golden_seam.sv rtl/golden_seam_node.sv sim144/golden_cell6_circ_obs_p2.sv
           sim144/payload_multi_na_p2.sv sim144/node156_fwd.sv sim144/node156_inv.sv
           sim144/coupling_layer.sv sim144/full_machine5.sv} {
  read_verilog -sv $sd/$f
}
foreach h {rom_adj rom_parity rom_phase rom_loop rom_assign rom_f15} {
  if {[file exists $sd/sim144/$h.hex]} { add_files -norecurse $sd/sim144/$h.hex }
}
synth_design -top full_machine5 -part xck26-sfvc784-2LV-c -mode out_of_context
create_clock -period 40.000 -name clk [get_ports clk]
set u [report_utilization -return_string]
set fh [open $rr/util_fm5_synth.rpt w]; puts $fh $u; close $fh
puts "======== full_machine5 SYNTH ========"
foreach line [split $u "\n"] {
  if {[regexp {CLB LUTs|LUT as Logic|LUT as Memory|CLB Registers|CARRY8|Block RAM Tile|DSPs} $line]} { puts "  $line" }
}
opt_design
place_design
route_design
set u2 [report_utilization -return_string]
set fh2 [open $rr/util_fm5_routed.rpt w]; puts $fh2 $u2; close $fh2
puts "======== full_machine5 ROUTED ========"
foreach line [split $u2 "\n"] {
  if {[regexp {CLB LUTs|LUT as Logic|LUT as Memory|CLB Registers|CARRY8|Block RAM Tile|DSPs} $line]} { puts "  $line" }
}
set sta [report_timing_summary -return_string]
set fh3 [open $rr/sta_fm5_routed.rpt w]; puts $fh3 [report_timing -max_paths 1 -return_string]; close $fh3
foreach line [split $sta "\n"] { if {[regexp {WNS|TNS|Timing} $line]} { puts "  $line" } }
puts "FM5-DONE"
