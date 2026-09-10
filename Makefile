SHELL := /bin/bash

PYTHON ?= python3
VENV ?= $(CURDIR)/.venv
PY := $(VENV)/bin/python
PIP := $(VENV)/bin/pip
PYTHONPATH := $(CURDIR)/compiler:$(CURDIR)/machine
VARIANT ?= p3

.PHONY: dcp setup doctor check-generated python-test rtl-test verify-captures \
        verify-artifacts self-contained reproduce silicon-build clean

setup:
	@test -x "$(PY)" || "$(PYTHON)" -m venv "$(VENV)"
	@"$(PIP)" install --disable-pip-version-check -q -r requirements.txt

doctor:
	@for tool in python3 iverilog vvp verilator yosys make; do \
		command -v "$$tool" >/dev/null || { echo "MISSING $$tool"; exit 1; }; \
	done
	@echo "HOST TOOLCHAIN PRESENT"

check-generated: setup
	@"$(PY)" sim/generate_vertices.py
	@"$(PY)" sim/generate_carrier.py --check

python-test: setup check-generated
	@PYTHONPATH="$(PYTHONPATH)" "$(PY)" -m pytest -q compiler machine

rtl-test: setup check-generated
	@$(MAKE) -C sim test VENV="$(VENV)" PYTHON="$(PY)"

verify-captures: setup
	@"$(PY)" silicon/sim/verify_captures.py

verify-artifacts:
	@sha256sum -c SHA256SUMS

self-contained:
	@"$(PYTHON)" scripts/check_repo.py

reproduce: doctor self-contained python-test rtl-test verify-captures verify-artifacts
	@echo "ICOSIAN REPRODUCTION: ALL CHECKS PASSED"

silicon-build:
	@silicon/scripts/build.sh "$(VARIANT)"

clean:
	@$(MAKE) -C sim clean
	@rm -rf .pytest_cache compiler/__pycache__ machine/__pycache__ .venv

# Rejoin the N=8 post-route checkpoint from its two committed parts and VERIFY it.
# The file is 112,051,705 bytes, over GitHub's 104,857,600 single-file hard limit,
# and gzip -9 only reaches 106,320,164 because a .dcp is already a deflate container.
dcp:
	@cd silicon/evidence/checkpoints && \
	  cat post_route_n8.dcp.part0 post_route_n8.dcp.part1 > post_route_n8.dcp && \
	  sha256sum -c post_route_n8.dcp.sha256 && \
	  echo "DCP REJOINED AND VERIFIED"
