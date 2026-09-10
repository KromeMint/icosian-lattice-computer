connect
targets -set -filter {name =~ "*PS TAP*"}
set s [mrd -force -value 0xFF5E0040]
puts "PLLSTATUS $s"
set c [mrd -force -value 0xFF5E00C0]
puts "PL0REF $c"
disconnect
