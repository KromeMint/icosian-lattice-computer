# OOC synth of the 216-plate array. Two runs: folded seam, and isolated control.
set part xck26-sfvc784-2LV-c
foreach {mode tag} {1 folded 0 isolated} {
  puts "=============== SEAM_MODE=$mode ($tag) ==============="
  create_project -in_memory -part $part
  read_verilog -sv {icosian_216.sv prime_group_tick.sv}
  synth_design -top icosian_216_top -part $part -mode out_of_context \
               -generic SEAM_MODE=$mode -generic NB=7
  report_utilization -file util_216_$tag.rpt
  set lut [get_property SLICE_LUTS [get_cells -hier -filter {PRIMITIVE_GROUP==LUT}] ]
  puts "---- $tag ----"
  puts "LUT   [llength [get_cells -hier -filter {PRIMITIVE_GROUP==LUT}]]"
  puts "FF    [llength [get_cells -hier -filter {PRIMITIVE_GROUP==FLOP_LATCH}]]"
  puts "DSP   [llength [get_cells -hier -filter {PRIMITIVE_GROUP==DSP}]]"
  puts "BRAM  [llength [get_cells -hier -filter {PRIMITIVE_GROUP==BLOCKRAM}]]"
  puts "CARRY [llength [get_cells -hier -filter {REF_NAME=~CARRY*}]]"
  close_project
}
puts "ALL DONE"
