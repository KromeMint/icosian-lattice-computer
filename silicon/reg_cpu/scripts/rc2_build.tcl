# Made repository-relative 112122Z SEP 26 (AIO). The run-folder original carried
# absolute paths to a Desktop run folder, the repo tree and ~/.cache. check_repo.py
# rejects any absolute home path, including one written inside a comment.
set here [file normalize [file dirname [info script]]]
set root [file normalize [file join $here ..]]        ;# silicon/reg_cpu
set repo [file normalize [file join $root .. ..]]     ;# repository root
if {[info exists ::env(ICOSIAN_BUILD_ROOT)]} {
    set build [file normalize $::env(ICOSIAN_BUILD_ROOT)]
} else {
    set build [file join $repo build vivado]
}
file mkdir $build
# Build golden_reg_cpu (register-ISA CPU) onto xck26 running factorial(5).
set part xck26-sfvc784-2LV-c
set rtl  [file join $repo rtl]
set dst  $build
set proj [file join $build regcpu_proj]
set plfreq [expr {[info exists ::env(PLFREQ)] ? $::env(PLFREQ) : 150}]

puts "PROG: create_project"
file delete -force $proj
create_project rc $proj -part $part
set_property board_part xilinx.com:kv260_som:part0:2.0 [current_project]

puts "PROG: add sources (golden_reg_cpu + golden_add + golden_mul + harness) + program"
add_files -norecurse [list $rtl/golden_add.sv $rtl/golden_mul.sv \
  $rtl/golden_reg_cpu.sv $dst/reg_cpu_top.sv]
add_files -norecurse [list $dst/prog_fact.hex]
set_property file_type {Memory Initialization Files} [get_files prog_fact.hex]

puts "PROG: ILA ip (probe0=128 {halted,zflag,pc,r_out_a,r_out_b}, probe1=8, depth 1024)"
create_ip -name ila -vendor xilinx.com -library ip -version 6.2 -module_name ila_0
set_property -dict [list CONFIG.C_NUM_OF_PROBES {2} CONFIG.C_PROBE0_WIDTH {128} \
  CONFIG.C_PROBE1_WIDTH {8} CONFIG.C_DATA_DEPTH {1024}] [get_ips ila_0]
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
add_files -norecurse [glob $proj/rc.gen/sources_1/bd/bd/hdl/bd_wrapper.v]

puts "PROG: set top + synth"
set_property top reg_cpu_top [current_fileset]
update_compile_order -fileset sources_1
synth_design -top reg_cpu_top -part $part
report_utilization -file $dst/util_rc_synth.rpt
puts "PROG: DONE-SYNTH-OK"

puts "PROG: opt/place/route"
opt_design
place_design
route_design
report_timing_summary -file $dst/sta_rc.rpt -max_paths 10
report_utilization -file $dst/util_rc_impl.rpt
set wns [get_property SLACK [lindex [get_timing_paths -max_paths 1 -nworst 1 -setup] 0]]
set plclk [get_clocks -quiet clk_pl_0]
if {[llength $plclk] == 0} { set plclk [lindex [get_clocks] 0] }
set clkper [get_property PERIOD $plclk]
set fmax [expr {1000.0 / ($clkper - $wns)}]
puts "PROG: WNS(setup) = $wns  requested=${plfreq}MHz  PS-delivered period=${clkper}ns \
([format %.1f [expr {1000.0/$clkper}]] MHz)  fmax=[format %.1f $fmax] MHz"
write_checkpoint -force $dst/post_route_rc.dcp
set_property SEVERITY {Warning} [get_drc_checks NSTD-1]
set_property SEVERITY {Warning} [get_drc_checks UCIO-1]
write_bitstream -force $dst/reg_cpu.bit
write_debug_probes -force $dst/reg_cpu.ltx
puts "PROG: DONE-BITSTREAM bit=$dst/reg_cpu.bit"
