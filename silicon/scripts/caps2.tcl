create_project -in_memory -part xck26-sfvc784-2LV-c
puts "CAP PS_IP:  [get_ipdefs -all *zynq_ultra_ps_e* -quiet]"
puts "CAP ILA_IP: [get_ipdefs -all *:ila:* -quiet]"
puts "CAP VIO_IP: [get_ipdefs -all *:vio:* -quiet]"
puts "CAP CLKWIZ: [get_ipdefs -all *clk_wiz* -quiet]"
puts "CAP PROC:   [get_ipdefs -all *proc_sys_reset* -quiet]"
