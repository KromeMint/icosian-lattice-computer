# What does Vivado 2026.1 give me for a KV260 PL bring-up harness?
puts "CAP BOARDS: [get_board_parts *kv260* -quiet] [get_board_parts *k26* -quiet]"
puts "CAP PS_IP:  [get_ipdefs -all *zynq_ultra_ps_e* -quiet]"
puts "CAP ILA_IP: [get_ipdefs -all *:ila:* -quiet]"
puts "CAP VIO_IP: [get_ipdefs -all *:vio:* -quiet]"
puts "CAP CLKWIZ: [get_ipdefs -all *clk_wiz* -quiet]"
