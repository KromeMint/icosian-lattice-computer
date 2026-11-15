# 216 plates with a FULL Z[phi] payload -> KV260 bitstream.
set here [file normalize [file dirname [info script]]]
source [file join $here .. silicon scripts common.tcl]
set part xck26-sfvc784-2LV-c
set proj [file join $vivado_root golden216_proj]
set plfreq [expr {[info exists ::env(PLFREQ)] ? $::env(PLFREQ) : 100}]
puts "PROG: create_project golden216 (216 plates, full Z\[phi\] payload)"
file delete -force $proj
create_project g216 $proj -part $part
set_property board_part xilinx.com:kv260_som:part0:2.0 [current_project]
add_files -norecurse [list $here/golden216_cell.sv $here/golden_seam_n.sv $here/golden216_top.sv]
puts "PROG: ILA (lab 28, pay 24, tick 6, ovf+st 4, cell 6; depth 1024)"
create_ip -name ila -vendor xilinx.com -library ip -version 6.2 -module_name ila_0
set_property -dict [list CONFIG.C_NUM_OF_PROBES {5} \
  CONFIG.C_PROBE0_WIDTH {28} CONFIG.C_PROBE1_WIDTH {24} CONFIG.C_PROBE2_WIDTH {6} \
  CONFIG.C_PROBE3_WIDTH {7} CONFIG.C_PROBE4_WIDTH {6} \
  CONFIG.C_DATA_DEPTH {4096}] [get_ips ila_0]
set_property generate_synth_checkpoint false [get_files ila_0.xci]
generate_target all [get_files ila_0.xci]
puts "PROG: VIO"
create_ip -name vio -vendor xilinx.com -library ip -version 3.0 -module_name vio_0
set_property -dict [list CONFIG.C_NUM_PROBE_OUT {5} CONFIG.C_NUM_PROBE_IN {3} \
  CONFIG.C_PROBE_OUT0_WIDTH {6} CONFIG.C_PROBE_OUT1_WIDTH {1} \
  CONFIG.C_PROBE_OUT2_WIDTH {7} CONFIG.C_PROBE_OUT3_WIDTH {8} CONFIG.C_PROBE_OUT4_WIDTH {3} \
  CONFIG.C_PROBE_IN0_WIDTH {3} CONFIG.C_PROBE_IN1_WIDTH {1} CONFIG.C_PROBE_IN2_WIDTH {1}] [get_ips vio_0]
set_property generate_synth_checkpoint false [get_files vio_0.xci]
generate_target all [get_files vio_0.xci]
puts "PROG: PS-only BD"
create_bd_design bd
set ps [create_bd_cell -type ip -vlnv [get_ipdefs -all *zynq_ultra_ps_e:3.5 -quiet] ps]
set_property -dict [list CONFIG.PSU__FPGA_PL0_ENABLE {1} \
  CONFIG.PSU__CRL_APB__PL0_REF_CTRL__FREQMHZ $plfreq CONFIG.PSU__USE__FABRIC__RST {1} \
  CONFIG.PSU__USE__M_AXI_GP0 {0} CONFIG.PSU__USE__M_AXI_GP2 {0}] $ps
create_bd_port -dir O -type clk pl_clk0
connect_bd_net [get_bd_pins ps/pl_clk0] [get_bd_ports pl_clk0]
create_bd_port -dir O pl_resetn0
connect_bd_net [get_bd_pins ps/pl_resetn0] [get_bd_ports pl_resetn0]
validate_bd_design
save_bd_design
set_property generate_synth_checkpoint false [get_files *bd.bd]
generate_target all [get_files *bd.bd]
make_wrapper -files [get_files *bd.bd] -top
add_files -norecurse [glob $proj/g216.gen/sources_1/bd/bd/hdl/bd_wrapper.v]
set_property top golden216_top [current_fileset]
update_compile_order -fileset sources_1
puts "PROG: synth_design"
synth_design -top golden216_top -part $part
report_utilization -file [file join $reports_root util_g216_synth.rpt]
report_utilization -hierarchical -file [file join $reports_root util_g216_synth_hier.rpt]
puts "PROG: DONE-SYNTH-OK"
opt_design
place_design
route_design
report_utilization -file [file join $reports_root util_g216_impl.rpt]
report_timing_summary -file [file join $reports_root sta_g216.rpt] -max_paths 20
set wns [get_property SLACK [lindex [get_timing_paths -max_paths 1 -nworst 1 -setup] 0]]
set per [expr {1000.0/$plfreq}]
puts "PROG: WNS = $wns ns at ${plfreq} MHz"
puts "PROG: FMAX = [expr {1000.0/($per - $wns)}] MHz"
write_checkpoint -force $proj/post_route_g216.dcp
set_property SEVERITY {Warning} [get_drc_checks NSTD-1]
set_property SEVERITY {Warning} [get_drc_checks UCIO-1]
write_bitstream -force $proj/golden216.bit
write_debug_probes -force $proj/golden216.ltx
puts "PROG: DONE-BITSTREAM bit=$proj/golden216.bit"
