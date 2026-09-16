# Repository-relative paths shared by the Vivado and XSDB scripts.
set scripts_dir [file normalize [file dirname [info script]]]
set silicon_root [file normalize [file join $scripts_dir ..]]
set repo_root [file normalize [file join $silicon_root ..]]

if {[info exists ::env(ICOSIAN_BUILD_ROOT)]} {
    set vivado_root [file normalize $::env(ICOSIAN_BUILD_ROOT)]
} else {
    set vivado_root [file join $repo_root build vivado]
}
# Reports live in the repo (tracked, findable), NOT in the scratch build root.
# Override with REPORTS_ROOT if you need them elsewhere.
if {[info exists ::env(REPORTS_ROOT)]} {
    set reports_root [file normalize $::env(REPORTS_ROOT)]
} else {
    set reports_root [file join $silicon_root reports]
}
file mkdir $vivado_root
file mkdir $reports_root

# ⛔ Bound Vivado parallelism. Unbounded synth on this 15 GiB host spiked to ~10 GB across parallel
# task_workers, drove available memory negative, and triggered a kill-storm (earlyoom can't touch
# vivado/claude — they are in --avoid — so it hammered Steam 287x). Cap threads so the peak stays
# survivable. Override with VIVADO_MAXTHREADS if you have the RAM. (No-op for xsdb-only scripts.)
if {[llength [info commands set_param]]} {
    set _mt [expr {[info exists ::env(VIVADO_MAXTHREADS)] ? $::env(VIVADO_MAXTHREADS) : 3}]
    catch {set_param general.maxThreads $_mt}
}
