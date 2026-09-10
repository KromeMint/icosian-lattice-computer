# Co-resident build: the arithmetic machine (golden_machine_simd, N=8) and the
# permutation machine (prime_group_tick) on one die, cross-certified from a single
# ILA capture. Made repository-relative 102215Z SEP 26 (AIO) — the staged original
# carried three absolute paths (an out-of-tree Emulation dir, a Desktop run folder
# and ~/.cache), which scripts/check_repo.py correctly rejects. Same convention as
# scan15_build_simd.tcl: paths come from common.tcl, outputs land under build/.
source [file join [file dirname [file normalize [info script]]] common.tcl]
set part xck26-sfvc784-2LV-c
set src  $repo_root
set proj [file join $vivado_root scan15_proj_cores]
set plfreq [expr {[info exists ::env(PLFREQ)] ? $::env(PLFREQ) : 100}]

puts "PROG: create_project"
file delete -force $proj
create_project scan15 $proj -part $part
set_property board_part xilinx.com:kv260_som:part0:2.0 [current_project]

puts "PROG: add sources (CO-RESIDENT: golden_machine_simd N=8 + prime_group_tick)"
add_files -norecurse [list \
  $src/rtl/golden_add.sv $src/rtl/golden_mul.sv $src/rtl/golden_qmul_p.sv \
  $src/rtl/golden_norm.sv $src/rtl/golden_norm_full.sv \
  $src/rtl/golden_tick_p3.sv $src/rtl/golden_machine_simd.sv \
  $src/rtl/prime_group_tick.sv $silicon_root/rtl/scan15_top_coresident.sv]
add_files -norecurse [list $src/sim/generated/machine_init.hex]
set_property file_type {Memory Initialization Files} [get_files machine_init.hex]

puts "PROG: ILA ip (3 probes: rd_q 128, rd_s 16, perm_label 7)"
create_ip -name ila -vendor xilinx.com -library ip -version 6.2 -module_name ila_0
set_property -dict [list CONFIG.C_NUM_OF_PROBES {3} CONFIG.C_PROBE0_WIDTH {128} \
  CONFIG.C_PROBE1_WIDTH {16} CONFIG.C_PROBE2_WIDTH {7} CONFIG.C_DATA_DEPTH {1024}] [get_ips ila_0]
set_property generate_synth_checkpoint false [get_files ila_0.xci]
generate_target all [get_files ila_0.xci]

puts "PROG: PS-only BD (clock/reset source)"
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
add_files -norecurse [glob $proj/scan15.gen/sources_1/bd/bd/hdl/bd_wrapper.v]

puts "PROG: set top + synth"
set_property top scan15_top_coresident [current_fileset]
update_compile_order -fileset sources_1
synth_design -top scan15_top_coresident -part $part
report_utilization -file [file join $reports_root util_cores_synth.rpt]
puts "PROG: DONE-SYNTH-OK"

puts "PROG: opt/place/route (constraint pl_clk0 = $plfreq MHz)"
opt_design
place_design
route_design
report_timing_summary -file [file join $reports_root sta_cores.rpt] -max_paths 10
report_utilization -file [file join $reports_root util_cores_impl.rpt]
set wns [get_property SLACK [lindex [get_timing_paths -max_paths 1 -nworst 1 -setup] 0]]
puts "PROG: WNS(setup) = $wns  at ${plfreq}MHz constraint"
write_checkpoint -force $proj/post_route_cores.dcp
puts "PROG: write_bitstream"
set_property SEVERITY {Warning} [get_drc_checks NSTD-1]
set_property SEVERITY {Warning} [get_drc_checks UCIO-1]
write_bitstream -force $proj/scan15_cores.bit
write_debug_probes -force $proj/scan15_cores.ltx
puts "PROG: DONE-BITSTREAM bit=$proj/scan15_cores.bit"
