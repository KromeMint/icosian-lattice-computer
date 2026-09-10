SHELL := /bin/bash

PYTHON ?= python3
ROOT := $(abspath $(dir $(lastword $(MAKEFILE_LIST)))/..)
VENV ?= $(ROOT)/.venv
PY := $(VENV)/bin/python
SIM_BUILD := build/verilator
R := $(ROOT)/rtl
TB := $(ROOT)/tb
RTL := $(R)/prime_group_tick.sv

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
	@PATH="$(VENV)/bin:$$PATH" $(PY) run_sim.py

seam:
	@mkdir -p build
	@iverilog -g2012 -o build/golden_seam_tb $(R)/golden_seam.sv $(TB)/golden_seam_tb.sv
	@vvp build/golden_seam_tb

seam-plate:
	@mkdir -p build
	@iverilog -g2012 -o build/golden_seam_plate_tb \
	    $(R)/golden_seam.sv $(R)/golden_seam_node.sv $(R)/golden_seam_plate.sv \
	    $(TB)/golden_seam_plate_tb.sv
	@vvp build/golden_seam_plate_tb

alu:
	@mkdir -p build
	@iverilog -g2012 -o build/golden_alu_tb \
	    $(R)/golden_add.sv $(R)/golden_mul.sv $(R)/golden_qmul.sv \
	    $(R)/golden_norm.sv $(R)/golden_norm_full.sv $(R)/golden_tick.sv \
	    $(TB)/golden_alu_tb.sv
	@vvp build/golden_alu_tb

where-what: generated/vertices.hex
	@mkdir -p build
	@iverilog -g2012 -o build/where_what_tb \
	    $(R)/golden_add.sv $(R)/golden_mul.sv $(R)/golden_qmul.sv \
	    $(R)/golden_norm.sv $(R)/golden_norm_full.sv $(R)/golden_tick.sv \
	    $(TB)/where_what_tb.sv
	@vvp build/where_what_tb

tick-plate: generated/vertices.hex
	@mkdir -p build
	@iverilog -g2012 -o build/tick_plate_tb \
	    $(R)/golden_add.sv $(R)/golden_mul.sv $(R)/golden_qmul.sv \
	    $(R)/golden_norm.sv $(R)/golden_norm_full.sv $(R)/golden_tick.sv \
	    $(R)/golden_tick_plate.sv $(TB)/tick_plate_tb.sv
	@vvp build/tick_plate_tb

generated/vertices.hex: generate_vertices.py
	@$(PYTHON) generate_vertices.py

norm:
	@mkdir -p build
	@iverilog -g2012 -o build/golden_norm_tb \
	    $(R)/golden_add.sv $(R)/golden_mul.sv $(R)/golden_qmul.sv \
	    $(R)/golden_norm.sv $(R)/golden_norm_full.sv $(R)/golden_tick.sv \
	    $(TB)/golden_norm_tb.sv
	@vvp build/golden_norm_tb

norm-w16:
	@mkdir -p build
	@iverilog -g2012 -DGOLDEN_W=16 -o build/golden_norm_tb_w16 \
	    $(R)/golden_add.sv $(R)/golden_mul.sv $(R)/golden_qmul.sv \
	    $(R)/golden_norm.sv $(R)/golden_norm_full.sv $(R)/golden_tick.sv \
	    $(TB)/golden_norm_tb.sv
	@vvp build/golden_norm_tb_w16

where-what-w16: generated/vertices.hex
	@mkdir -p build
	@iverilog -g2012 -DGOLDEN_W=16 -o build/where_what_tb_w16 \
	    $(R)/golden_add.sv $(R)/golden_mul.sv $(R)/golden_qmul.sv \
	    $(R)/golden_norm.sv $(R)/golden_norm_full.sv $(R)/golden_tick.sv \
	    $(TB)/where_what_tb.sv
	@vvp build/where_what_tb_w16

carrier: generated/vertices.hex
	@mkdir -p build
	@iverilog -g2012 -o build/golden_carrier_tb \
	    $(R)/golden_add.sv $(R)/golden_mul.sv $(R)/golden_qmul.sv \
	    $(R)/golden_norm.sv $(R)/golden_norm_full.sv $(R)/golden_tick.sv \
	    $(R)/golden_seam.sv $(R)/golden_seam_node.sv $(R)/golden_seam_plate.sv \
	    $(R)/golden_carrier.sv $(TB)/golden_carrier_tb.sv
	@vvp build/golden_carrier_tb

generated/machine_init.hex generated/machine_I0.hex: generate_vertices.py
	@$(PYTHON) generate_vertices.py

machine: generated/vertices.hex generated/perm.hex generated/machine_init.hex generated/machine_I0.hex
	@mkdir -p build
	@iverilog -g2012 -DGOLDEN_W=16 -o build/golden_machine_tb \
	    $(R)/golden_add.sv $(R)/golden_mul.sv $(R)/golden_qmul.sv \
	    $(R)/golden_norm.sv $(R)/golden_norm_full.sv $(R)/golden_tick.sv \
	    $(R)/golden_machine.sv $(TB)/golden_machine_tb.sv
	@vvp build/golden_machine_tb

lint: check-generated
	@verilator --lint-only --Wall -Wno-fatal --top-module prime_group_tick $(RTL)
	@verilator --lint-only --Wall -Wno-fatal --top-module golden_seam_plate \
	    $(R)/golden_seam.sv $(R)/golden_seam_node.sv $(R)/golden_seam_plate.sv

synth: check-generated
	@mkdir -p build
	@yosys -p 'read_verilog -sv $(RTL); hierarchy -top prime_group_tick; proc; opt; techmap; opt; stat' \
	  | tee build/yosys-stat.txt
	@yosys -p 'read_verilog -sv $(R)/golden_seam.sv $(R)/golden_seam_node.sv $(R)/golden_seam_plate.sv; hierarchy -top golden_seam_plate; proc; opt; techmap; opt; stat' \
	  | tee build/yosys-seam-plate-stat.txt

test: sim seam seam-plate alu where-what tick-plate norm carrier lint synth
	@printf '%s\n' 'PRIME RTL EMULATION: ALL CHECKS PASSED'

waves:
	@gtkwave build/dump.fst >/dev/null 2>&1 &

clean:
	@rm -rf build sim_build __pycache__ $(ROOT)/tb/__pycache__
