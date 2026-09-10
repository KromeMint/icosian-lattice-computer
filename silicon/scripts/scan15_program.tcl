set scripts_dir [file normalize [file dirname [info script]]]
set silicon_root [file normalize [file join $scripts_dir ..]]
set bit [expr {[info exists ::env(BITF)] ? $::env(BITF) : [file join $silicon_root bitstream scan15.bit]}]
set ltx [expr {[info exists ::env(LTXF)] ? $::env(LTXF) : [file join $silicon_root bitstream scan15.ltx]}]

puts "PROG: open hw manager"
open_hw_manager
puts "PROG: connect hw_server"
connect_hw_server
puts "PROG: targets = [get_hw_targets]"
open_hw_target
puts "PROG: devices = [get_hw_devices]"
# pick the PL device (Zynq US+ = xczu*, not the arm_dap)
set dev ""
foreach d [get_hw_devices] {
  if {[string match -nocase *zu* $d] || [string match -nocase *ck26* $d]} { set dev $d }
}
if {$dev eq ""} { set dev [lindex [get_hw_devices] end] }
puts "PROG: chosen device = $dev"
current_hw_device $dev
refresh_hw_device -update_hw_probes false $dev

set_property PROGRAM.FILE $bit $dev
set_property PROBES.FILE  $ltx $dev
puts "PROG: programming..."
program_hw_devices $dev
puts "PROG: PROGRAMMED-OK"
refresh_hw_device $dev
puts "PROG: ILAs = [get_hw_ilas -of_objects $dev -quiet]"
puts "PROG: DONE-PROGRAM"
