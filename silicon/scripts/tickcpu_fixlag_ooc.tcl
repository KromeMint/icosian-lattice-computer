# OOC synth: DOES FIXING THE LAG REMOVE 1,680 LUT FROM `tick_cpu`, AND IS THE COMPARATOR CHEAP
# ENOUGH THAT MUXING THE VERDICT WOULD BEAT MUXING THE STATE?
#
# ⛔ `-flatten_hierarchy none` AND `create_project -in_memory`, COPIED FROM `synth_tickcpu.tcl`
#    DELIBERATELY. The 4,045 LUT tick_cpu anchor and the 1,680 lag_barrel anchor came from THAT
#    script with THAT mode. My own lag runs used `rebuilt`. Scoring a new build against an anchor
#    from a different build mode is the error already committed twice in this watch, so the baseline
#    is re-synthesized HERE, in the anchor's mode, in the same session.
#
# PREDICTIONS, IN PROSE, BEFORE THE RUN:
#   tick_cpu          reproduce ~4,045 LUT / 1,705 FF / 0 DSP
#   tick_cpu_fixlag   ~2,365 LUT (-1,680, -41.5%) / ~1,701 FF (the 4-bit lagreg goes too) / 0 DSP
#   dcount_probe      C = ? ESTIMATE ~350 LUT, BOUNDED 150-450. ⚠ My LUT estimates have been
#                     PESSIMISTIC three times this watch (priced literal comparators at 2-3, measured
#                     1.2), so this is measured, not reasoned.
#
# THE DECISION RULE, FIXED BEFORE THE NUMBER IS KNOWN:
#   state-mux (today) = 1,680 + C      verdict-mux = N*C + ~16
#   break-even at N=16  ->  C ~ 111 LUT
#   C < 111  ⇒ muxing the VERDICT beats muxing the STATE at every N; move the comparator ahead of
#              the mux and the dialable lag gets cheap.
#   C > 111  ⇒ a FIXED lag is the only win, and for a dialable lag the mux must STAY on the state
#              side. Say so plainly and do not pursue the verdict-mux.
#
# FALSIFIER for the fixlag arm: a drop much smaller than 1,680 means `lagreg` fans out somewhere
# beyond the barrel, or the synthesizer was already sharing that mux.
#
# Facts only in the puts.
set ROOT [file normalize [file join [file dirname [info script]] .. ..]]
set part xck26-sfvc784-2LV-c
set rr $ROOT/silicon/reports
set sd $ROOT/silicon/coresident/interferometer

proc arm {name top files rr part} {
    puts "PROG: ===== $name  top=$top ====="
    if {[catch {
        create_project -in_memory -part $part
        set_param general.maxThreads 1
        foreach f $files { read_verilog -sv $f }
        synth_design -top $top -mode out_of_context -flatten_hierarchy none
        set u [report_utilization -return_string]
        set fh [open $rr/util_$name.rpt w]; puts $fh $u; close $fh
        set lutn "?"; set lutm "?"; set ffn "?"; set dspn "?"
        foreach line [split $u "\n"] {
            if {[regexp {CLB LUTs\*?\s*\|\s*(\d+)}   $line -> m]} {set lutn $m}
            if {[regexp {LUT as Memory\s*\|\s*(\d+)} $line -> m]} {set lutm $m}
            if {[regexp {CLB Registers\s*\|\s*(\d+)} $line -> m]} {set ffn  $m}
            if {[regexp {DSPs\s*\|\s*(\d+)}          $line -> m]} {set dspn $m}
        }
        puts "PROG: RESULT $name LUT=$lutn LUTMEM=$lutm FF=$ffn DSP=$dspn"
        close_project
    } err]} { puts "PROG: ERR $name -> $err" }
}

arm fl_tickcpu_base  tick_cpu        [list $sd/tick_cpu.sv $sd/perm_inject_arm.sv $sd/lag_barrel.sv $sd/carrier_perm_comb.sv] $rr $part
arm fl_tickcpu_fixed tick_cpu_fixlag [list $sd/tick_cpu_fixlag.sv $sd/perm_inject_arm.sv $sd/lag_barrel_const.sv $sd/carrier_perm_comb.sv] $rr $part
arm fl_dcount_probe  dcount_probe    [list $sd/tick_cpu_fixlag.sv $sd/perm_inject_arm.sv $sd/lag_barrel_const.sv $sd/carrier_perm_comb.sv] $rr $part
arm fl_lagbarrel     lag_barrel      [list $sd/lag_barrel.sv $sd/carrier_perm_comb.sv] $rr $part
puts "PROG: FIXLAG-DONE"
