# scan-15 silicon harness, stage 1: build block design + synth (fail fast).
# PS supplies pl_clk0/reset; golden_machine is the DUT; VIO drives it, ILA observes.
# JTAG bring-up (no PS software, no SD, no OS). Prints PROG markers for background diag.
source [file join [file dirname [file normalize [info script]]] common.tcl]
set part  xck26-sfvc784-2LV-c
set board xilinx.com:kv260_som:part0:2.0
set proj  [file join $vivado_root scan15_proj]
set src   $repo_root

puts "PROG: create_project"
file delete -force $proj
create_project scan15 $proj -part $part
set_property board_part $board [current_project]

puts "PROG: add sources"
add_files -norecurse [list \
  $src/rtl/golden_add.sv $src/rtl/golden_mul.sv $src/rtl/golden_qmul.sv \
  $src/rtl/golden_norm.sv $src/rtl/golden_norm_full.sv $src/rtl/golden_tick.sv \
  $src/rtl/golden_machine.sv]
# BRAM/reg init image for the 120x9 file ($readmemh in golden_machine)
add_files -norecurse [list $src/sim/generated/machine_init.hex]
set_property file_type {Memory Initialization Files} [get_files machine_init.hex]

puts "PROG: block design"
create_bd_design bd
# --- PS: used ONLY as the PL clock/reset source. On silicon the QSPI FSBL has
#     already configured the PS clocks, so pl_clk0 is live when we JTAG the PL.
#     Configure pl_clk0 explicitly (do not rely on the board preset), and turn
#     off the AXI masters so nothing is left dangling. ---
set ps [create_bd_cell -type ip -vlnv [get_ipdefs -all *zynq_ultra_ps_e:3.5 -quiet] ps]
set_property -dict [list \
  CONFIG.PSU__FPGA_PL0_ENABLE {1} \
  CONFIG.PSU__CRL_APB__PL0_REF_CTRL__FREQMHZ {100} \
  CONFIG.PSU__USE__FABRIC__RST {1} \
  CONFIG.PSU__USE__M_AXI_GP0 {0} \
  CONFIG.PSU__USE__M_AXI_GP2 {0} \
] $ps
puts "PROG: PS clk pin = [get_bd_pins ps/pl_clk0 -quiet] ; resetn = [get_bd_pins ps/pl_resetn0 -quiet]"
# --- reset sync ---
set rst [create_bd_cell -type ip -vlnv [get_ipdefs -all *proc_sys_reset:5.0 -quiet] rst]
connect_bd_net [get_bd_pins ps/pl_clk0]        [get_bd_pins rst/slowest_sync_clk]
connect_bd_net [get_bd_pins ps/pl_resetn0]     [get_bd_pins rst/ext_reset_in]
# --- DUT ---
set dut [create_bd_cell -type module -reference golden_machine dut]
connect_bd_net [get_bd_pins ps/pl_clk0] [get_bd_pins dut/clk]
connect_bd_net [get_bd_pins rst/peripheral_reset] [get_bd_pins dut/rst]
# --- VIO: drive load_I,start,nscans,rd_idx ; probe busy,done,ovf,scans_done ---
set vio [create_bd_cell -type ip -vlnv [get_ipdefs -all *:vio:3.0 -quiet] vio]
set_property -dict [list CONFIG.C_NUM_PROBE_OUT {4} CONFIG.C_NUM_PROBE_IN {4} \
  CONFIG.C_PROBE_OUT0_WIDTH {1} CONFIG.C_PROBE_OUT1_WIDTH {1} \
  CONFIG.C_PROBE_OUT2_WIDTH {5} CONFIG.C_PROBE_OUT3_WIDTH {7} \
  CONFIG.C_PROBE_IN0_WIDTH {1} CONFIG.C_PROBE_IN1_WIDTH {1} \
  CONFIG.C_PROBE_IN2_WIDTH {1} CONFIG.C_PROBE_IN3_WIDTH {5}] $vio
connect_bd_net [get_bd_pins ps/pl_clk0] [get_bd_pins vio/clk]
connect_bd_net [get_bd_pins vio/probe_out0] [get_bd_pins dut/load_I]
connect_bd_net [get_bd_pins vio/probe_out1] [get_bd_pins dut/start]
connect_bd_net [get_bd_pins vio/probe_out2] [get_bd_pins dut/nscans]
connect_bd_net [get_bd_pins vio/probe_out3] [get_bd_pins dut/rd_idx]
connect_bd_net [get_bd_pins dut/busy]       [get_bd_pins vio/probe_in0]
connect_bd_net [get_bd_pins dut/done]       [get_bd_pins vio/probe_in1]
connect_bd_net [get_bd_pins dut/ovf]        [get_bd_pins vio/probe_in2]
connect_bd_net [get_bd_pins dut/scans_done] [get_bd_pins vio/probe_in3]
# --- ILA on the read bus rd_q(128b)+rd_s(16b) ---
set ila [create_bd_cell -type ip -vlnv [get_ipdefs -all *:ila:6.2 -quiet] ila]
set_property -dict [list CONFIG.C_NUM_OF_PROBES {2} CONFIG.C_DATA_DEPTH {1024}] $ila
connect_bd_net [get_bd_pins ps/pl_clk0] [get_bd_pins ila/clk]
connect_bd_net [get_bd_pins dut/rd_q]   [get_bd_pins ila/probe0]
connect_bd_net [get_bd_pins dut/rd_s]   [get_bd_pins ila/probe1]
# set probe widths AFTER connecting so they stick to the connected nets
set_property -dict [list CONFIG.C_PROBE0_WIDTH {128} CONFIG.C_PROBE1_WIDTH {16}] $ila

puts "PROG: validate + wrapper"
validate_bd_design
regenerate_bd_layout
save_bd_design
generate_target all [get_files *bd.bd]
make_wrapper -files [get_files *bd.bd] -top
add_files -norecurse $proj/scan15.gen/sources_1/bd/bd/hdl/bd_wrapper.v
set_property top bd_wrapper [current_fileset]
update_compile_order -fileset sources_1

puts "PROG: synth_design"
synth_design -top bd_wrapper -part $part
puts "PROG: utilization"
report_utilization
puts "PROG: DONE-STAGE1-SYNTH-OK"
