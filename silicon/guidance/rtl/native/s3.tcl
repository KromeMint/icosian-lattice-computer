set part xck26-sfvc784-2LV-c
read_verilog -sv [split $::env(SRCS)]
synth_design -top native72_alpha -part $part -mode out_of_context -generic W=$::env(WW) -flatten_hierarchy none -no_srlextract
create_clock -name clk -period 10.0 [get_ports clk]
set lut [llength [get_cells -hier -filter {REF_NAME =~ LUT*}]]
set ff  [llength [get_cells -hier -filter {REF_NAME =~ FD*}]]
set dsp [llength [get_cells -hier -filter {REF_NAME == DSP48E2}]]
set proj [expr {36*4*2*$::env(WW)*2}]
set ratio [expr {double($ff)/double($proj)}]
if {$ratio < 0.95} { error "PRUNED at W=$::env(WW): ff=$ff proj=$proj ratio=$ratio" }
set wns [get_property SLACK [get_timing_paths -delay_type max]]
puts [format "WSWEEP W=%s LUT=%d FF=%d DSP=%d FFGATE=%.4f WNS=%s" $::env(WW) $lut $ff $dsp $ratio $wns]
if {$wns ne "" && $wns > 0} { puts [format "WFMAX W=%s %.3f MHz" $::env(WW) [expr {1000.0/(10.0-$wns)}]] }
