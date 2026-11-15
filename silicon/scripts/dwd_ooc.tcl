# =============================================================================================
# OOC synth: THE 8x SPOKE DE-DUPLICATION, SCORED AGAINST ITS OWN BASELINE IN THE SAME RUN.
#
# WHY BOTH TOPS ARE IN HERE. BENCHMARKS.md publishes 24,545 LUT @10^6 and 86,294 @10^7 for the
# baseline deepwheel, but `grep -Rn sieve_dw --include=*.tcl silicon/` finds NO script and
# silicon/reports/ holds NO deepwheel report -- those anchors have no retained artifact. Scoring
# a new build against a number whose build mode I cannot inspect is exactly the error already
# committed once today (predicted "186,499 FF" against an OOC run, where 186,499 was POST-ROUTE
# with VIO+ILA+dbg_hub). So the baseline is re-synthesized HERE, same part, same probe period,
# same flatten mode, same session. The DELTA is the result; the absolute numbers are secondary.
#
# PREDICTION, STATED BEFORE THE RUN (also recorded in the Desktop milestone):
#   FF    dedup ~2,000-2,400 vs baseline ~14,400      (counter FF bits 1,815 vs 14,520)
#   LUT   dedup ~7,000-9,000 vs baseline ~24,500      (~3x, matching the doc's "net ~3-4x")
#   fmax  ROUGHLY UNCHANGED, ~240 MHz +/- 30. The NP-input strike OR is UNTOUCHED in this stage
#         and that fan-in is what the doc blames for the 301->192 MHz drift. A recovery toward
#         300 MHz is NOT predicted here; it belongs to the OR-tree pipeline (stage B).
#   DSP   0.  THIS IS THE FALSIFIER. The whole premise is that the per-spoke offset collapses to
#         a LITERAL constant comparator. Constants are emitted as literals in the source, never
#         as localparam array lookups, because a merely parameterised index cost 48 DSP48E2 once.
#   BRAM  0.
#
# Facts only below this line. No conclusions in puts statements -- interpretation goes in the
# report after reading the output.
# =============================================================================================
source [file join [file dirname [file normalize [info script]]] common.tcl]
set part   xck26-sfvc784-2LV-c
set period 10.0   ;# 100 MHz probe clock -> fmax = 1000/(period - WNS)

# tops to sweep: override with DWD_TOPS, default = the 10^5 and 10^6 pairs
if {[info exists ::env(DWD_TOPS)]} {
    set pairs $::env(DWD_TOPS)
} else {
    set pairs {
        sieve_dw5   rtl/sieve_dw5.sv
        sieve_dwd5  rtl/sieve_dwd5.sv
        sieve_dw6   rtl/sieve_dw6.sv
        sieve_dwd6  rtl/sieve_dwd6.sv
    }
}

foreach {top src} $pairs {
    puts "PROG: ===== $top ====="
    if {[catch {
        read_verilog -sv [file join $silicon_root $src]
        synth_design -mode out_of_context -top $top -part $part -flatten_hierarchy rebuilt
        create_clock -name clk -period $period [get_ports clk]
        set ur [file join $reports_root dwd_${top}_util.rpt]
        set tr [file join $reports_root dwd_${top}_timing.rpt]
        report_utilization -file $ur
        report_timing_summary -file $tr -max_paths 5
        set wns [get_property SLACK [lindex [get_timing_paths -max_paths 1 -nworst 1 -setup] 0]]
        set fh [open $ur r]; set txt [read $fh]; close $fh
        set lutn "?"; set lutm "?"; set ffn "?"; set dspn "?"; set bram "?"; set c8 "?"
        foreach line [split $txt "\n"] {
            if {[regexp {CLB LUTs\*?\s*\|\s*(\d+)}        $line -> m]} {set lutn $m}
            if {[regexp {LUT as Memory\s*\|\s*(\d+)}      $line -> m]} {set lutm $m}
            if {[regexp {CLB Registers\s*\|\s*(\d+)}      $line -> m]} {set ffn  $m}
            if {[regexp {DSPs\s*\|\s*(\d+)}               $line -> m]} {set dspn $m}
            if {[regexp {Block RAM Tile\s*\|\s*(\d+)}     $line -> m]} {set bram $m}
            if {[regexp {CARRY8\s*\|\s*(\d+)}             $line -> m]} {set c8   $m}
        }
        # logic levels on the worst setup path: the fan-in witness for the strike OR
        set ll [get_property LOGIC_LEVELS [lindex [get_timing_paths -max_paths 1 -nworst 1 -setup] 0]]
        set fmax [expr {1000.0/($period - $wns)}]
        puts "PROG: RESULT $top LUT=$lutn LUTMEM=$lutm FF=$ffn DSP=$dspn BRAM=$bram CARRY8=$c8 WNS=$wns LL=$ll fmax=[format %.1f $fmax]"
    } err]} { puts "PROG: ERR $top -> $err" }
    remove_files -quiet [get_files -quiet *]
    close_design -quiet
}
puts "PROG: DWD-DONE"
