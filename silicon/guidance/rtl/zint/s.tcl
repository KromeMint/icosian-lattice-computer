set_param general.maxThreads 1
read_verilog -sv {ztick8.sv ztick8_engine.sv}
synth_design -top ztick8_engine -part xck26-sfvc784-2LV-c -mode out_of_context -no_srlextract
create_clock -name clk -period 2.000 [get_ports clk]
opt_design -quiet
report_utilization -hierarchical
set lut [llength [get_cells -hier -filter {PRIMITIVE_GROUP==LUT}]]
set ff  [llength [get_cells -hier -filter {PRIMITIVE_GROUP==FLOP_LATCH}]]
set dsp [llength [get_cells -hier -filter {REF_NAME==DSP48E2}]]
set crry [llength [get_cells -hier -filter {REF_NAME==CARRY8}]]
set srl [llength [get_cells -hier -filter {REF_NAME==SRL16E || REF_NAME==SRLC32E}]]
puts "ZTICK8_RESULT LUT=$lut FF=$ff DSP=$dsp CARRY8=$crry SRL=$srl"
report_timing_summary -no_header -quiet
