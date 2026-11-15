# OOC synth: IS `lag_barrel`'s 1,680 LUT THE LAG, OR THE k-SELECT MUX?
#
# `lag_barrel` (NB=7, KMAX=16) measures 1,680 LUT / 0 FF / 0 DSP standalone on 840 bits.
# 1,680 / 840 = EXACTLY 2.00 LUT per bit = a 16:1 mux in two LUT6 levels. The 15-stage
# carrier_perm_comb chain is a PERMUTATION, i.e. pure wiring.
#
# PREDICTION, IN PROSE, BEFORE THE RUN:
#   lag_barrel            port k      ~1,680 LUT   (reproduce the standalone anchor)
#   lag_barrel_const      K=15 param  ~0 LUT       all 15 stages still present; ONLY the mux differs
#   lag_barrel_const_k3   K=3  param  ~0 LUT       fewer stages; if also 0, stages cost NOTHING
#   FF 0 and DSP 0 in all three (the whole thing is combinational).
# FALSIFIER: a parameterised k still costing >100 LUT means the permute chain is NOT free. That
# would be a much more important finding than the mux result, and it would contradict the routed
# carrier's measured "Logic Levels 0, 93% wire".
#
# ⛔ K=15 is deliberate: it keeps ALL FIFTEEN chain stages alive so the ONLY difference from
#    lag_barrel is port-k vs parameter-k. A smaller K would prune stages too and confound the two.
#
# Facts only in the puts. Interpretation goes in the report after reading the output.
source [file join [file dirname [file normalize [info script]]] common.tcl]
set part   xck26-sfvc784-2LV-c
set period 10.0

set srcs [list \
    [file join $silicon_root coresident interferometer carrier_perm_comb.sv] \
    [file join $silicon_root coresident interferometer lag_barrel.sv] \
    [file join $silicon_root coresident interferometer lag_barrel_const.sv] ]

foreach top {lag_barrel lag_barrel_const lag_barrel_const_k3} {
    puts "PROG: ===== $top ====="
    if {[catch {
        foreach s $srcs { read_verilog -sv $s }
        synth_design -mode out_of_context -top $top -part $part -flatten_hierarchy rebuilt
        set ur [file join $reports_root lagc_${top}_util.rpt]
        report_utilization -file $ur
        set fh [open $ur r]; set txt [read $fh]; close $fh
        set lutn "?"; set lutm "?"; set ffn "?"; set dspn "?"
        foreach line [split $txt "\n"] {
            if {[regexp {CLB LUTs\*?\s*\|\s*(\d+)}   $line -> m]} {set lutn $m}
            if {[regexp {LUT as Memory\s*\|\s*(\d+)} $line -> m]} {set lutm $m}
            if {[regexp {CLB Registers\s*\|\s*(\d+)} $line -> m]} {set ffn  $m}
            if {[regexp {DSPs\s*\|\s*(\d+)}          $line -> m]} {set dspn $m}
        }
        puts "PROG: RESULT $top LUT=$lutn LUTMEM=$lutm FF=$ffn DSP=$dspn"
    } err]} { puts "PROG: ERR $top -> $err" }
    remove_files -quiet [get_files -quiet *]
    close_design -quiet
}
puts "PROG: LAGC-DONE"
