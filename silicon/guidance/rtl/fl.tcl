read_verilog -sv {fib_lane_shift.sv}
synth_design -top fib_lane_shift -part xck26-sfvc784-2LV-c -mode out_of_context -generic W=20 -flatten_hierarchy none -no_srlextract
set lut [llength [get_cells -hier -filter {PRIMITIVE_GROUP == CLB && REF_NAME =~ LUT*}]]
set ff [llength [get_cells -hier -filter {REF_NAME =~ FD*}]]
set c8 [llength [get_cells -hier -filter {REF_NAME == CARRY8}]]
if {[llength [get_cells -hier]] == 0} { puts "FL_QB"; exit 2 }
puts "FIB_LANE_FIXED LUT=$lut FF=$ff CARRY8=$c8"
