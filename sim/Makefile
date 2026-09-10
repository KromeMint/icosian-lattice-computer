SHELL := /bin/bash

PYTHON ?= python3
VENV := /home/user/.cache/prime-rtl-emulation/venv
PY := $(VENV)/bin/python
SIM_BUILD := build/verilator
RTL := rtl/prime_group_tick.sv

.PHONY: all setup generate check-generated sim seam seam-plate alu where-what where-what-w16 tick-plate norm norm-w16 carrier machine lint synth test waves clean

all: test

setup:
	@test -x $(PY) || { mkdir -p $(dir $(VENV)); $(PYTHON) -m venv $(VENV); }
	@$(PY) -m pip install --disable-pip-version-check -q -r requirements.txt

generate:
	@$(PYTHON) generate_carrier.py

check-generated:
	@$(PYTHON) generate_carrier.py --check

sim: setup check-generated
	@mkdir -p build
	@PATH="$(CURDIR)/$(VENV)/bin:$$PATH" $(PY) run_sim.py

seam:
	@mkdir -p build
	@iverilog -g2012 -o build/golden_seam_tb rtl/golden_seam.sv tb/golden_seam_tb.sv
	@vvp build/golden_seam_tb

seam-plate:
	@mkdir -p build
	@iverilog -g2012 -o build/golden_seam_plate_tb \
	    rtl/golden_seam.sv rtl/golden_seam_node.sv rtl/golden_seam_plate.sv \
	    tb/golden_seam_plate_tb.sv
	@vvp build/golden_seam_plate_tb

alu:
	@mkdir -p build
	@iverilog -g2012 -o build/golden_alu_tb \
	    rtl/golden_add.sv rtl/golden_mul.sv rtl/golden_qmul.sv \
	    rtl/golden_norm.sv rtl/golden_norm_full.sv rtl/golden_tick.sv \
	    tb/golden_alu_tb.sv
	@vvp build/golden_alu_tb

where-what: generated/vertices.hex
	@mkdir -p build
	@iverilog -g2012 -o build/where_what_tb \
	    rtl/golden_add.sv rtl/golden_mul.sv rtl/golden_qmul.sv \
	    rtl/golden_norm.sv rtl/golden_norm_full.sv rtl/golden_tick.sv \
	    tb/where_what_tb.sv
	@vvp build/where_what_tb

tick-plate: generated/vertices.hex
	@mkdir -p build
	@iverilog -g2012 -o build/tick_plate_tb \
	    rtl/golden_add.sv rtl/golden_mul.sv rtl/golden_qmul.sv \
	    rtl/golden_norm.sv rtl/golden_norm_full.sv rtl/golden_tick.sv \
	    rtl/golden_tick_plate.sv tb/tick_plate_tb.sv
	@vvp build/tick_plate_tb

generated/vertices.hex: generate_vertices.py
	@$(PYTHON) generate_vertices.py

norm:
	@mkdir -p build
	@iverilog -g2012 -o build/golden_norm_tb \
	    rtl/golden_add.sv rtl/golden_mul.sv rtl/golden_qmul.sv \
	    rtl/golden_norm.sv rtl/golden_norm_full.sv rtl/golden_tick.sv \
	    tb/golden_norm_tb.sv
	@vvp build/golden_norm_tb

norm-w16:
	@mkdir -p build
	@iverilog -g2012 -DGOLDEN_W=16 -o build/golden_norm_tb_w16 \
	    rtl/golden_add.sv rtl/golden_mul.sv rtl/golden_qmul.sv \
	    rtl/golden_norm.sv rtl/golden_norm_full.sv rtl/golden_tick.sv \
	    tb/golden_norm_tb.sv
	@vvp build/golden_norm_tb_w16

where-what-w16: generated/vertices.hex
	@mkdir -p build
	@iverilog -g2012 -DGOLDEN_W=16 -o build/where_what_tb_w16 \
	    rtl/golden_add.sv rtl/golden_mul.sv rtl/golden_qmul.sv \
	    rtl/golden_norm.sv rtl/golden_norm_full.sv rtl/golden_tick.sv \
	    tb/where_what_tb.sv
	@vvp build/where_what_tb_w16

carrier: generated/vertices.hex
	@mkdir -p build
	@iverilog -g2012 -o build/golden_carrier_tb \
	    rtl/golden_add.sv rtl/golden_mul.sv rtl/golden_qmul.sv \
	    rtl/golden_norm.sv rtl/golden_norm_full.sv rtl/golden_tick.sv \
	    rtl/golden_seam.sv rtl/golden_seam_node.sv rtl/golden_seam_plate.sv \
	    rtl/golden_carrier.sv tb/golden_carrier_tb.sv
	@vvp build/golden_carrier_tb

generated/machine_init.hex generated/machine_I0.hex: generate_vertices.py
	@$(PYTHON) generate_vertices.py

machine: generated/vertices.hex generated/perm.hex generated/machine_init.hex generated/machine_I0.hex
	@mkdir -p build
	@iverilog -g2012 -DGOLDEN_W=16 -o build/golden_machine_tb \
	    rtl/golden_add.sv rtl/golden_mul.sv rtl/golden_qmul.sv \
	    rtl/golden_norm.sv rtl/golden_norm_full.sv rtl/golden_tick.sv \
	    rtl/golden_machine.sv tb/golden_machine_tb.sv
	@vvp build/golden_machine_tb

lint: check-generated
	@verilator --lint-only --Wall -Wno-fatal --top-module prime_group_tick $(RTL)
	@verilator --lint-only --Wall -Wno-fatal --top-module golden_seam_plate \
	    rtl/golden_seam.sv rtl/golden_seam_node.sv rtl/golden_seam_plate.sv

synth: check-generated
	@mkdir -p build
	@yosys -p 'read_verilog -sv $(RTL); hierarchy -top prime_group_tick; proc; opt; techmap; opt; stat' \
	  | tee build/yosys-stat.txt
	@yosys -p 'read_verilog -sv rtl/golden_seam.sv rtl/golden_seam_node.sv rtl/golden_seam_plate.sv; hierarchy -top golden_seam_plate; proc; opt; techmap; opt; stat' \
	  | tee build/yosys-seam-plate-stat.txt

test: sim seam seam-plate alu where-what tick-plate norm carrier lint synth
	@printf '%s\n' 'PRIME RTL EMULATION: ALL CHECKS PASSED'

waves:
	@gtkwave build/dump.fst >/dev/null 2>&1 &

clean:
	@rm -rf build sim_build __pycache__ tb/__pycache__
