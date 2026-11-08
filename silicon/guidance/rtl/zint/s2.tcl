set_param general.maxThreads 1
read_verilog -sv {ztick8.sv ztick8_engine.sv}
synth_design -top ztick8_engine -part xck26-sfvc784-2LV-c -mode out_of_context -no_srlextract
create_clock -name clk -period 2.000 [get_ports clk]
# ⛔ POSITIVE CONTROL FIRST: prove the QUERY can see cells at all before reporting any zero.
set all [get_cells -hier]
puts "CTRL total cells in netlist = [llength $all]"
set hist [dict create]
foreach c $all {
  set r [get_property REF_NAME $c]
  dict incr hist $r
}
foreach {k v} $hist { puts "CELL $k = $v" }
report_utilization -file util.rpt
puts "ZT_DONE"
report_timing_summary -file timing.rpt -no_header
