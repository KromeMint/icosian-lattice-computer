# Repository-relative paths shared by the Vivado and XSDB scripts.
set scripts_dir [file normalize [file dirname [info script]]]
set silicon_root [file normalize [file join $scripts_dir ..]]
set repo_root [file normalize [file join $silicon_root ..]]

if {[info exists ::env(ICOSIAN_BUILD_ROOT)]} {
    set vivado_root [file normalize $::env(ICOSIAN_BUILD_ROOT)]
} else {
    set vivado_root [file join $repo_root build vivado]
}
set reports_root [file join $vivado_root reports]
file mkdir $vivado_root
file mkdir $reports_root
