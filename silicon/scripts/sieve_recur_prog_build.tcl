source [file join [file dirname [file normalize [info script]]] common.tcl]
set part xck26-sfvc784-2LV-c
set proj [file join $vivado_root sieve_recur_prog_proj]
set plfreq [expr {[info exists ::env(PLFREQ)] ? $::env(PLFREQ) : 25}]

puts "PROG: create_project"
file delete -force $proj
create_project sieve_recur_prog $proj -part $part
set_property board_part xilinx.com:kv260_som:part0:2.0 [current_project]

puts "PROG: add sources"
add_files -norecurse [list $silicon_root/rtl/sieve_recur_prog_core.sv $silicon_root/rtl/sieve_recur_prog_top.sv]

puts "PROG: VIO ip (runtime window in/out; no ILA)"
create_ip -name vio -vendor xilinx.com -library ip -version 3.0 -module_name vio_0
set_property -dict [list \
  CONFIG.C_NUM_PROBE_IN {4} \
  CONFIG.C_PROBE_IN0_WIDTH {24} CONFIG.C_PROBE_IN1_WIDTH {24} \
  CONFIG.C_PROBE_IN2_WIDTH {1}  CONFIG.C_PROBE_IN3_WIDTH {24} \
  CONFIG.C_NUM_PROBE_OUT {2} \
  CONFIG.C_PROBE_OUT0_WIDTH {24} CONFIG.C_PROBE_OUT1_WIDTH {1} \
  CONFIG.C_PROBE_OUT0_INIT_VAL {0x0021c2} CONFIG.C_PROBE_OUT1_INIT_VAL {0x0} \
  CONFIG.C_EN_PROBE_IN_ACTIVITY {0}] [get_ips vio_0]
set_property generate_synth_checkpoint false [get_files vio_0.xci]
generate_target all [get_files vio_0.xci]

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
add_files -norecurse [glob $proj/sieve_recur_prog.gen/sources_1/bd/bd/hdl/bd_wrapper.v]

puts "PROG: set top + synth"
set_property top sieve_recur_prog_top [current_fileset]
update_compile_order -fileset sources_1
synth_design -top sieve_recur_prog_top -part $part
report_utilization -file [file join $reports_root sieve_recur_prog_util.rpt]
puts "PROG: DONE-SYNTH-OK"

puts "PROG: opt/place/route"
opt_design
place_design
route_design
report_timing_summary -file [file join $reports_root sieve_recur_prog_timing.rpt] -max_paths 10
set wns [get_property SLACK [lindex [get_timing_paths -max_paths 1 -nworst 1 -setup] 0]]
puts "PROG: WNS(setup) = $wns  (positive = timing MET at ${plfreq}MHz)"
report_power -file [file join $reports_root sieve_recur_prog_power.rpt]
report_utilization -file [file join $reports_root sieve_recur_prog_util_impl.rpt]
puts "PROG: write_bitstream"
set_property SEVERITY {Warning} [get_drc_checks NSTD-1]
set_property SEVERITY {Warning} [get_drc_checks UCIO-1]
write_bitstream -force $proj/sieve_recur_prog.bit
write_debug_probes -force $proj/sieve_recur_prog.ltx
file mkdir [file join $silicon_root bitstream]
file copy -force $proj/sieve_recur_prog.bit [file join $silicon_root bitstream sieve_recur_prog.bit]
file copy -force $proj/sieve_recur_prog.ltx [file join $silicon_root bitstream sieve_recur_prog.ltx]
puts "PROG: DONE-BITSTREAM bit=$proj/sieve_recur_prog.bit"
