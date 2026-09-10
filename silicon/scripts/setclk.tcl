connect
targets
catch {targets -set -filter {name =~ "*PSU*"}}
puts "SEL [targets]"
set b [mrd -force -value 0xFF5E00C0]
puts "BEFORE $b"
mwr -force 0xFF5E00C0 0x01043200
after 200
set a [mrd -force -value 0xFF5E00C0]
puts "AFTER $a"
disconnect
