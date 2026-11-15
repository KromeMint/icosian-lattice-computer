# Build the co-resident-BOTH top onto xck26: arith + permutation self-cert + perm_cpu + register CPU.
set ROOT [file normalize [file join [file dirname [info script]] .. .. ..]]
set part xck26-sfvc784-2LV-c
set S    "$ROOT"
set dst  "$::env(HOME)/Desktop/KV260-scan15/runs/coresident-both"
set proj $::env(HOME)/.cache/cob_proj
set plfreq [expr {[info exists ::env(PLFREQ)] ? $::env(PLFREQ) : 100}]

puts "PROG: create_project"
file delete -force $proj
create_project cob $proj -part $part
set_property board_part xilinx.com:kv260_som:part0:2.0 [current_project]

puts "PROG: add sources (arith + perm + perm_cpu + reg_cpu + harness)"
add_files -norecurse [list \
  $S/rtl/golden_add.sv $S/rtl/golden_mul.sv $S/rtl/golden_norm.sv $S/rtl/golden_norm_full.sv \
  $S/rtl/golden_mul_cp.sv $S/rtl/golden_qmul_lc.sv $S/rtl/golden_qmul_rc.sv \
  $S/rtl/golden_tick_const.sv $S/rtl/golden_machine_const.sv $S/rtl/prime_group_tick.sv \
  $S/compiler/perm_cpu/rtl/perm_cpu.sv $S/rtl/golden_reg_cpu.sv $dst/coresident_both.sv]
add_files -norecurse [list $dst/machine_init.hex $dst/rom_g5.hex $dst/rom_g6.hex \
  $dst/rom_tick.hex $dst/prog.hex $dst/prog_fact.hex]
foreach h {machine_init rom_g5 rom_g6 rom_tick prog prog_fact} {
  set_property file_type {Memory Initialization Files} [get_files $h.hex] }

puts "PROG: ILA ip (probe0=128 rd_q, probe1=32 {perm_label,rd_s}, probe2=64 CPU verdicts)"
create_ip -name ila -vendor xilinx.com -library ip -version 6.2 -module_name ila_0
set_property -dict [list CONFIG.C_NUM_OF_PROBES {3} CONFIG.C_PROBE0_WIDTH {128} \
  CONFIG.C_PROBE1_WIDTH {32} CONFIG.C_PROBE2_WIDTH {64} CONFIG.C_DATA_DEPTH {1024} \
  CONFIG.C_ADV_TRIGGER {false} CONFIG.C_EN_STRG_QUAL {0} CONFIG.C_TRIGIN_EN {false} \
  CONFIG.C_TRIGOUT_EN {false} CONFIG.ALL_PROBE_SAME_MU {true} CONFIG.ALL_PROBE_SAME_MU_CNT {1}] [get_ips ila_0]
set_property generate_synth_checkpoint false [get_files ila_0.xci]
generate_target all [get_files ila_0.xci]

puts "PROG: PS-only BD (PL0 = $plfreq MHz requested)"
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
add_files -norecurse [glob $proj/cob.gen/sources_1/bd/bd/hdl/bd_wrapper.v]

puts "PROG: set top + synth"
set_property top coresident_both [current_fileset]
update_compile_order -fileset sources_1
synth_design -top coresident_both -part $part
report_utilization -file $dst/util_cob_synth.rpt
puts "PROG: DONE-SYNTH-OK"

puts "PROG: opt/place/route (congestion-aware directives)"
opt_design
place_design -directive AltSpreadLogic_high
phys_opt_design
route_design -directive AggressiveExplore
report_timing_summary -file $dst/sta_cob.rpt -max_paths 10
report_utilization -file $dst/util_cob_impl.rpt
set wns [get_property SLACK [lindex [get_timing_paths -max_paths 1 -nworst 1 -setup] 0]]
set plclk [get_clocks -quiet clk_pl_0]
if {[llength $plclk] == 0} { set plclk [lindex [get_clocks] 0] }
set clkper [get_property PERIOD $plclk]
set fmax [expr {1000.0 / ($clkper - $wns)}]
puts "PROG: WNS(setup) = $wns  requested=${plfreq}MHz  PS-delivered period=${clkper}ns \
([format %.1f [expr {1000.0/$clkper}]] MHz)  fmax=[format %.1f $fmax] MHz"
write_checkpoint -force $dst/post_route_cob.dcp
set_property SEVERITY {Warning} [get_drc_checks NSTD-1]
set_property SEVERITY {Warning} [get_drc_checks UCIO-1]
write_bitstream -force $dst/coresident_both.bit
write_debug_probes -force $dst/coresident_both.ltx
puts "PROG: DONE-BITSTREAM bit=$dst/coresident_both.bit"
