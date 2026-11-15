set part xck26-sfvc784-2LV-c
create_project -in_memory -part $part
read_verilog -sv {icosian216_init.sv scaled_perm_coupled_init.sv}
synth_design -top icosian216_init -part $part -mode out_of_context
report_utilization -file util_216_init2.rpt
puts "INIT216B DONE"
