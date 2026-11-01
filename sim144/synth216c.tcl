set part xck26-sfvc784-2LV-c
create_project -in_memory -part $part
read_verilog -sv {icosian216_cells.sv scaled_perm_coupled.sv prime_group_tick.sv}
synth_design -top icosian216_cells -part $part -mode out_of_context
report_utilization -file util_216_cells.rpt
report_timing_summary -file timing_216_cells.rpt
puts "SYNTH216CELLS DONE"
