# Read PS clock config over JTAG (non-intrusive). CRL_APB register map, ZU+:
#   PL0_REF_CTRL 0xFF5E00C0  bit24=CLKACT, [21:16]=DIV1, [13:8]=DIV0, [2:0]=SRCSEL
#   IOPLL_CTRL   0xFF5E0020 , RPLL_CTRL 0xFF5E0030 , APLL_CTRL 0xFD1A0020
connect
targets
# pick the APU/PSU target for register reads
catch {targets -set -filter {name =~ "*PSU*"}} e0
puts "SEL: [targets]"
foreach {name addr} {PL0_REF_CTRL 0xFF5E00C0 PL1_REF_CTRL 0xFF5E00C4 IOPLL_CTRL 0xFF5E0020 RPLL_CTRL 0xFF5E0030} {
  if {[catch {set v [mrd -force -value $addr]} err]} {
    puts "READ $name $addr FAILED: $err"
  } else {
    puts "READ $name $addr = $v"
  }
}
disconnect
