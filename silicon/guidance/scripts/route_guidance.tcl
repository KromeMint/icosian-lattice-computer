# PLACE AND ROUTE the guidance stack, OOC (no pin constraints needed).
# ⛔ DSP/BRAM filters: REF_NAME == DSP48E2 exactly, cross-checked against report_utilization.
#   PRIMITIVE_GROUP == DSP reads 0 on 23 DSPs in Vivado 2026.1; REF_NAME =~ DSP* overcounts 9x.
set part xck26-sfvc784-2LV-c
set TOP $::env(RTOP)
read_verilog -sv $::env(SRCS)
set_property include_dirs $::env(INCD) [current_fileset]
synth_design -top $TOP -part $part -mode out_of_context {*}$::env(GEN) -flatten_hierarchy none -no_srlextract
create_clock -name clk -period 10.0 [get_ports clk]
proc rpt {stage} {
  set lut [llength [get_cells -hier -filter {REF_NAME =~ LUT*}]]
  set ff  [llength [get_cells -hier -filter {REF_NAME =~ FD*}]]
  set dsp [llength [get_cells -hier -filter {REF_NAME == DSP48E2}]]
  set br  [llength [get_cells -hier -filter {REF_NAME =~ RAMB18* || REF_NAME =~ RAMB36*}]]
  set srl [llength [get_cells -hier -filter {REF_NAME =~ SRL*}]]
  set wns [get_property SLACK [get_timing_paths -delay_type max]]
  set whs [get_property SLACK [get_timing_paths -delay_type min]]
  puts "RT_$stage LUT=$lut FF=$ff DSP=$dsp BRAM=$br SRL=$srl WNS=$wns WHS=$whs"
  if {$wns ne "" && $wns > 0} { puts [format "RT_${stage}_FMAX %.3f MHz" [expr {1000.0/(10.0-$wns)}]] }
}
rpt SYNTH
opt_design -quiet;    rpt OPT
place_design -quiet;  rpt PLACE
phys_opt_design -quiet
route_design -quiet;  rpt ROUTE
report_utilization -file [file join [pwd] "util_$TOP.rpt"] -quiet
set uf [open [file join [pwd] "util_$TOP.rpt"] r]; set ud [read $uf]; close $uf
set udsp "NF"; set ubr "NF"
foreach line [split $ud "\n"] {
  if {[regexp {\|\s*DSPs\s*\|\s*(\d+)\s*\|} $line -> n]} { set udsp $n }
  if {[regexp {\|\s*Block RAM Tile\s*\|\s*([\d\.]+)\s*\|} $line -> n]} { set ubr $n }
}
set dsp [llength [get_cells -hier -filter {REF_NAME == DSP48E2}]]
puts "RT_CROSSCHECK get_cells_DSP=$dsp report_util_DSPs=$udsp report_util_BRAM=$ubr"
if {$udsp ne "NF" && $udsp != $dsp} { error "INSTRUMENT DISAGREEMENT: $dsp vs $udsp" }
# ⛔ THE GATES. These ERROR, they do not warn.
set wns [get_property SLACK [get_timing_paths -delay_type max]]
set whs [get_property SLACK [get_timing_paths -delay_type min]]
set fails {}
if {$dsp != 0} { lappend fails "DSP=$dsp -- the architecture claims 0" }
if {[llength [get_cells -hier -filter {REF_NAME =~ RAMB18* || REF_NAME =~ RAMB36*}]] != 0} { lappend fails "BRAM != 0" }
if {[llength [get_cells -hier -filter {REF_NAME =~ SRL*}]] != 0} { lappend fails "SRL != 0" }
if {$wns < 0} { lappend fails "TIMING FAILED post-route: WNS=$wns" }
if {$whs < 0} { lappend fails "HOLD FAILED post-route: WHS=$whs" }
if {[llength $fails] > 0} {
  puts "RT_GATE_FAIL"; foreach f $fails { puts "  ⛔ $f" }
  error "POST-ROUTE GATES FAILED -- do not carry these numbers forward."
}
puts "RT_GATES_PASS $TOP"
puts "RT_DONE $TOP"
