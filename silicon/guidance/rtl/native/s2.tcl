set part xck26-sfvc784-2LV-c
set TOP $::env(STOP)
read_verilog -sv [split $::env(SRCS)]
synth_design -top $TOP -part $part -mode out_of_context -flatten_hierarchy none -no_srlextract
create_clock -name clk -period 10.0 [get_ports clk]
set lut [llength [get_cells -hier -filter {REF_NAME =~ LUT*}]]
set ff  [llength [get_cells -hier -filter {REF_NAME =~ FD*}]]
set dsp [llength [get_cells -hier -filter {REF_NAME == DSP48E2}]]
set car [llength [get_cells -hier -filter {REF_NAME =~ CARRY*}]]
# ⛔ THE PRUNING GATE. FF below the structural projection means instances were SHARED AWAY and
#   the LUT number is for fewer engines than asked for. This has bitten twice already tonight.
set proj $::env(FFPROJ)
set ratio [expr {double($ff)/double($proj)}]
puts [format "PP_FFGATE %s ff=%d projected=%d ratio=%.4f" $TOP $ff $proj $ratio]
if {$ratio < 0.95} { error "PRUNED: FF $ff is $ratio of the projected $proj -- instances were shared away" }
set wns [get_property SLACK [get_timing_paths -delay_type max]]
puts "PP_RESULT $TOP LUT=$lut FF=$ff DSP=$dsp CARRY=$car WNS=$wns"
if {$wns ne "" && $wns > 0} { puts [format "PP_FMAX $TOP %.3f MHz" [expr {1000.0/(10.0-$wns)}]] }
puts "PP_DONE $TOP"
