# Made repository-relative 112102Z SEP 26 (AIO). RES-COMP's source carries absolute paths
# to a Desktop run folder, the repo rtl/ and ~/.cache; check_repo.py rejects any absolute
# home path, including one inside a comment. Paths derive from this script's location.
# The clock-period read-back below is RES-COMP's fix (AIO-0063 -> RES-COMP-0042): the log
# now prints REQUESTED and PS-DELIVERED side by side so it cannot assert a constraint the
# hardware did not honour.
set here [file normalize [file dirname [info script]]]
set root [file normalize [file join $here ..]]        ;# silicon/two_buffer
set repo [file normalize [file join $root .. ..]]     ;# repository root
if {[info exists ::env(ICOSIAN_BUILD_ROOT)]} {
    set build [file normalize $::env(ICOSIAN_BUILD_ROOT)]
} else {
    set build [file join $repo build vivado]
}
file mkdir $build
# Build the two-buffer value+validity controller onto xck26. Modeled on the proven
# scan15_build_simd.tcl flow. Sources: the controller + its instantiated modules from the
# repo (upstream), plus the harness top here. PS-only BD for the fabric clock + ILA.
set part xck26-sfvc784-2LV-c
set rtl  [file join $repo rtl]
set dst  $build
set proj [file join $build two_buffer_proj]
set plfreq [expr {[info exists ::env(PLFREQ)] ? $::env(PLFREQ) : 100}]

puts "PROG: create_project"
file delete -force $proj
create_project tb $proj -part $part
set_property board_part xilinx.com:kv260_som:part0:2.0 [current_project]

puts "PROG: add sources (controller + prime_group_tick + golden_mul + golden_add + harness)"
add_files -norecurse [list \
  $rtl/golden_add.sv $rtl/golden_mul.sv $rtl/prime_group_tick.sv \
  $rtl/two_buffer_controller.sv $dst/two_buffer_top.sv]
add_files -norecurse [list $dst/two_buffer_phi.hex]
set_property file_type {Memory Initialization Files} [get_files two_buffer_phi.hex]

puts "PROG: ILA ip (probe0=128 node_closed, probe1=16 {done,ovf,closures}, depth 1024)"
create_ip -name ila -vendor xilinx.com -library ip -version 6.2 -module_name ila_0
set_property -dict [list CONFIG.C_NUM_OF_PROBES {2} CONFIG.C_PROBE0_WIDTH {128} \
  CONFIG.C_PROBE1_WIDTH {16} CONFIG.C_DATA_DEPTH {1024}] [get_ips ila_0]
set_property generate_synth_checkpoint false [get_files ila_0.xci]
generate_target all [get_files ila_0.xci]

puts "PROG: PS-only BD (clock/reset source, PL0 = $plfreq MHz)"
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
add_files -norecurse [glob $proj/tb.gen/sources_1/bd/bd/hdl/bd_wrapper.v]

puts "PROG: set top + synth"
set_property top two_buffer_top [current_fileset]
update_compile_order -fileset sources_1
synth_design -top two_buffer_top -part $part
report_utilization -file $dst/util_tb_synth.rpt
puts "PROG: DONE-SYNTH-OK"

puts "PROG: opt/place/route (constraint pl_clk0 = $plfreq MHz)"
opt_design
place_design
route_design
report_timing_summary -file $dst/sta_tb.rpt -max_paths 10
report_utilization -file $dst/util_tb_impl.rpt
set wns [get_property SLACK [lindex [get_timing_paths -max_paths 1 -nworst 1 -setup] 0]]
# Read the period the PS PLL ACTUALLY delivered (discrete divider steps != the requested
# FREQMHZ), so the log states the constraint the hardware honoured, not the one requested.
set plclk [get_clocks -quiet clk_pl_0]
if {[llength $plclk] == 0} { set plclk [lindex [get_clocks] 0] }
set clkper [get_property PERIOD $plclk]
set fmax [expr {1000.0 / ($clkper - $wns)}]
puts "PROG: WNS(setup) = $wns  requested=${plfreq}MHz  PS-delivered period=${clkper}ns \
([format %.1f [expr {1000.0/$clkper}]] MHz)  fmax=[format %.1f $fmax] MHz"
write_checkpoint -force $dst/post_route_tb.dcp
set_property SEVERITY {Warning} [get_drc_checks NSTD-1]
set_property SEVERITY {Warning} [get_drc_checks UCIO-1]
write_bitstream -force $dst/two_buffer.bit
write_debug_probes -force $dst/two_buffer.ltx
puts "PROG: DONE-BITSTREAM bit=$dst/two_buffer.bit"
