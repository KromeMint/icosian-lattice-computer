source [file join [file dirname [file normalize [info script]]] common.tcl]
set part xck26-sfvc784-2LV-c
set proj [file join $vivado_root sieve72_perm_proj]
set plfreq [expr {[info exists ::env(PLFREQ)] ? $::env(PLFREQ) : 25}]

puts "PROG: create_project"
file delete -force $proj
create_project sieve72_perm $proj -part $part
set_property board_part xilinx.com:kv260_som:part0:2.0 [current_project]

puts "PROG: add sources"
add_files -norecurse [list $silicon_root/rtl/sieve72_perm_core.sv $silicon_root/rtl/sieve72_perm_top.sv]
add_files -norecurse [list $silicon_root/rtl/sieve72_seed.hex]
set_property file_type {Memory Initialization Files} [get_files sieve72_seed.hex]

puts "PROG: ILA ip"
create_ip -name ila -vendor xilinx.com -library ip -version 6.2 -module_name ila_0
set_property -dict [list CONFIG.C_NUM_OF_PROBES {1} CONFIG.C_PROBE0_WIDTH {72} \
  CONFIG.C_DATA_DEPTH {1024}] [get_ips ila_0]
set_property generate_synth_checkpoint false [get_files ila_0.xci]
generate_target all [get_files ila_0.xci]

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
add_files -norecurse [glob $proj/sieve72_perm.gen/sources_1/bd/bd/hdl/bd_wrapper.v]

puts "PROG: set top + synth"
set_property top sieve72_perm_top [current_fileset]
update_compile_order -fileset sources_1
synth_design -top sieve72_perm_top -part $part
report_utilization -file [file join $reports_root sieve72_perm_util.rpt]
puts "PROG: DONE-SYNTH-OK"

puts "PROG: opt/place/route"
opt_design
place_design
route_design
report_timing_summary -file [file join $reports_root sieve72_perm_timing.rpt] -max_paths 10
set wns [get_property SLACK [lindex [get_timing_paths -max_paths 1 -nworst 1 -setup] 0]]
puts "PROG: PERM WNS(setup) = $wns  (positive = MET at ${plfreq}MHz)"
report_power -file [file join $reports_root sieve72_perm_power.rpt]
report_utilization -file [file join $reports_root sieve72_perm_util_impl.rpt]
puts "PROG: DONE-PERM-ROUTE"
