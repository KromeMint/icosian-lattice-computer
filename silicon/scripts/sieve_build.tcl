source [file join [file dirname [file normalize [info script]]] common.tcl]
set part xck26-sfvc784-2LV-c
set src  $repo_root
set proj [file join $vivado_root sieve_proj]
set plfreq [expr {[info exists ::env(PLFREQ)] ? $::env(PLFREQ) : 25}]

puts "PROG: create_project"
file delete -force $proj
create_project sieve $proj -part $part
set_property board_part xilinx.com:kv260_som:part0:2.0 [current_project]

puts "PROG: add sources"
add_files -norecurse [list \
  $src/silicon/coresident/interferometer/sieve_top.sv \
  $silicon_root/rtl/sieve_silicon_top.sv]
add_files -norecurse [list $silicon_root/rtl/sieve_seed.hex]
set_property file_type {Memory Initialization Files} [get_files sieve_seed.hex]

puts "PROG: ILA ip"
create_ip -name ila -vendor xilinx.com -library ip -version 6.2 -module_name ila_0
set_property -dict [list CONFIG.C_NUM_OF_PROBES {2} CONFIG.C_PROBE0_WIDTH {128} \
  CONFIG.C_PROBE1_WIDTH {16} CONFIG.C_DATA_DEPTH {1024}] [get_ips ila_0]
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
add_files -norecurse [glob $proj/sieve.gen/sources_1/bd/bd/hdl/bd_wrapper.v]

puts "PROG: set top + synth"
set_property top sieve_silicon_top [current_fileset]
update_compile_order -fileset sources_1
synth_design -top sieve_silicon_top -part $part
puts "PROG: utilization"
report_utilization -file [file join $reports_root sieve_util.rpt]
report_utilization
puts "PROG: DONE-SYNTH-OK"

puts "PROG: opt/place/route"
opt_design
place_design
route_design
report_timing_summary -file [file join $reports_root sieve_timing.rpt] -max_paths 10
set wns [get_property SLACK [lindex [get_timing_paths -max_paths 1 -nworst 1 -setup] 0]]
puts "PROG: WNS(setup) = $wns  (positive = timing MET at ${plfreq}MHz)"
report_power -file [file join $reports_root sieve_power.rpt]
report_utilization -file [file join $reports_root sieve_util_impl.rpt]
write_checkpoint -force $proj/post_route.dcp
puts "PROG: write_bitstream"
set_property SEVERITY {Warning} [get_drc_checks NSTD-1]
set_property SEVERITY {Warning} [get_drc_checks UCIO-1]
write_bitstream -force $proj/sieve.bit
write_debug_probes -force $proj/sieve.ltx
file mkdir [file join $silicon_root bitstream]
file copy -force $proj/sieve.bit [file join $silicon_root bitstream sieve.bit]
file copy -force $proj/sieve.ltx [file join $silicon_root bitstream sieve.ltx]
puts "PROG: DONE-BITSTREAM bit=$proj/sieve.bit ltx=$proj/sieve.ltx"
