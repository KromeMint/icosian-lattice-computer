connect
targets
catch {targets -set -filter {name =~ "*PSU*"}}
mwr -force 0xFF5E00C0 $::env(CLKVAL)
after 100
set a [mrd -force -value 0xFF5E00C0]
puts "CLKSET $::env(CLKVAL) -> $a"
disconnect
