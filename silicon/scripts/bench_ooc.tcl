# Out-of-context synth benchmarks (no board): utilization + timing (fmax) + vectorless power estimate
# for the new cores. Power here is a rough per-module vectorless estimate; the load-bearing whole-module
# figure remains the MEASURED 3.524 W (INA260). fmax = 1/(period - WNS).
source [file join [file dirname [file normalize [info script]]] common.tcl]
set part xck26-sfvc784-2LV-c
set period 10.0   ;# 100 MHz probe clock -> read WNS to get fmax
foreach {top src} {
    mr_unit               rtl/mr_unit.sv
    sieve_twoengine_core  rtl/sieve_twoengine_core.sv
    sieve_enum_core       rtl/sieve_enum_core.sv
    sieve_recur_prog_core rtl/sieve_recur_prog_core.sv
} {
    puts "PROG: ===== $top ====="
    if {[catch {
        read_verilog -sv [file join $silicon_root $src]
        synth_design -mode out_of_context -top $top -part $part -flatten_hierarchy rebuilt
        create_clock -name clk -period $period [get_ports clk]
        set ur [file join $reports_root bench_${top}_util.rpt]
        set tr [file join $reports_root bench_${top}_timing.rpt]
        set pr [file join $reports_root bench_${top}_power.rpt]
        report_utilization -file $ur
        report_timing_summary -file $tr -max_paths 5
        report_power -file $pr
        set wns [get_property SLACK [lindex [get_timing_paths -max_paths 1 -nworst 1 -setup] 0]]
        set fmax [expr {1000.0/($period - $wns)}]
        set lut  [get_property STAT.SYNTH.LUT   [current_design] -quiet]
        # scrape LUT/FF/DSP from the util report
        set fh [open $ur r]; set txt [read $fh]; close $fh
        set lutn "?"; set ffn "?"; set dspn "?"
        foreach line [split $txt "\n"] {
            if {[regexp {CLB LUTs\s*\|\s*(\d+)} $line -> m]} {set lutn $m}
            if {[regexp {CLB Registers\s*\|\s*(\d+)} $line -> m]} {set ffn $m}
            if {[regexp {DSPs\s*\|\s*(\d+)} $line -> m]} {set dspn $m}
        }
        set fhp [open $pr r]; set ptxt [read $fhp]; close $fhp
        set pw "?"
        foreach line [split $ptxt "\n"] { if {[regexp {Total On-Chip Power \(W\)\s*\|\s*([0-9.]+)} $line -> m]} {set pw $m} }
        puts "PROG: RESULT $top  LUT=$lutn  FF=$ffn  DSP=$dspn  WNS=$wns ns  fmax=[format %.1f $fmax] MHz  power(vecless)=$pw W"
    } err]} { puts "PROG: ERR $top -> $err" }
    remove_files -quiet [get_files -quiet *]
    close_design -quiet
}
puts "PROG: DONE-BENCH"
