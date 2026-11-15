# synth_icosian216_mag.tcl — HAILO, 030800Z NOV 26
#
# Measures the MAGNITUDE view (view 2 of 5) sitting on the ALREADY-ROUTED 216 carrier.
# Top = icosian216_mag = icosian216_rd (the shipped readout) + 4 x magnitude_tap_const.
#
# ⛔ THIS IS NOT `synth_mag216.tcl`. That script builds `ring216_magnitude_top`, a DIFFERENT
#    top using the DIALABLE magnitude_cpu/golden_mul, which measured 2,002 LUT / 48 DSP at
#    NP=1 on 02 NOV (util_mag216_1.rpt). Its NP=108 arm was KILLED by the RSS watchdog —
#    stderr "Terminated", MAG216-DONE absent — so that arm is NOT MEASURED, and the figure
#    it did produce is the neighbour one slot over, not this one.
#
# PREDICTION ON RECORD, stated in prose BEFORE this ran (no conclusions in print statements):
#   LUT  ~= 53,473  (45.7%)   = 52,641 routed carrier + ~832 for the four const taps
#   FF    = 186,499 EXACTLY   — the taps are stateless, so the carrier's count must not move
#   DSP   = 0                 — literal CA/CB fold at elaboration (golden_mul_cp)
#   LUTasMem = 0              — nonzero here is a CORESIDENCY VIOLATION, not a curiosity
# FALSIFIER: any DSP > 0 means the literal-in-the-source fold does NOT survive integration
#   onto the carrier, and "a constant is only free as a literal" needs re-deriving, not restating.
#
# -mode out_of_context is MANDATORY. Omitting it is why fm4 read 84.13% FF while its own
# DRC demanded 171%. Full-observability builds must be OOC.

set ROOT [file normalize [file join [file dirname [info script]] .. ..]]
set_param general.maxThreads 1

set sd $ROOT
set rr $sd/silicon/reports

create_project -in_memory -part xck26-sfvc784-2LV-c

read_verilog -sv $sd/rtl/golden_mul_cp.sv
read_verilog -sv $sd/sim144/magnitude_tap_const_0.sv
read_verilog -sv $sd/sim144/magnitude_tap_const_58.sv
read_verilog -sv $sd/sim144/magnitude_tap_const_61.sv
read_verilog -sv $sd/sim144/magnitude_tap_const_119.sv
read_verilog -sv $sd/sim144/scaled_perm_coupled_rd.sv
read_verilog -sv $sd/sim144/icosian216_rd.sv
read_verilog -sv $sd/sim144/icosian216_mag.sv

synth_design -top icosian216_mag -mode out_of_context -flatten_hierarchy none

set u [report_utilization -return_string]
set fh [open $rr/util_icosian216_mag.rpt w]
puts $fh $u
close $fh

# FACTS ONLY. The reading goes in the reply, after the output is read.
foreach line [split $u "\n"] {
  if {[regexp {CLB LUTs|LUT as Logic|LUT as Memory|CLB Registers|Register as Flip Flop|CARRY8|Block RAM Tile|DSPs} $line]} {
    puts "  $line"
  }
}

report_timing_summary -no_header -file $rr/timing_icosian216_mag.rpt

close_project
puts "ICOSIAN216MAG-DONE"
