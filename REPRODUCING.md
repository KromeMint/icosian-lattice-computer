# Reproducing the Icosian Computer

This repository is self-contained for the open-source software, RTL, recorded-silicon
verification, and the source inputs to the KV260 builds. Vendor tools and the physical
board are external requirements and are called out explicitly below.

## 1. Clone and reproduce offline results

Required host tools:

- Python 3.12 with `venv`
- GNU Make
- Icarus Verilog 12.x
- Verilator 5.020 or newer
- Yosys 0.33 or newer

On Ubuntu 24.04:

```bash
sudo apt-get update
sudo apt-get install -y python3-venv make iverilog verilator yosys
git clone https://github.com/KromeMint/icosian-lattice-computer.git
cd icosian-lattice-computer
make reproduce
```

`make reproduce` creates `.venv`, installs the pinned Python dependencies, and runs:

1. Cold regeneration of the 120-vertex carrier, permutation, and memory images.
2. Python tests for the exact arithmetic, programmable machine, compiler, carrier
   geometry, coherence model, topology ISA, and chip model.
3. Cocotb/Verilator, Icarus, Verilator-lint, and Yosys RTL checks.
4. Independent re-analysis of all 28 committed ILA CSV captures. The manifest checks
   both expected PASS points and deliberate overclock FAIL points.
5. SHA-256 verification of the committed reports, bitstreams, probes, captures, and
   primary silicon evidence.
6. A scan that rejects developer-machine paths from executable reproduction files.

The same command runs in `.github/workflows/reproduce.yml` on every push and pull request.

## 2. Recorded-silicon evidence

The offline verifier is available separately:

```bash
make verify-captures
```

The expected outcomes are in `silicon/captures/manifest.csv`. The decisive functional
edges are:

| Design | Last PASS | First FAIL | Meaning |
|---|---:|---:|---|
| Base, single-cycle tick | d15 | d14 | Original silicon edge |
| Qmul-boundary pipeline | d8 | d7 | About 1.9x the base clock |
| Normalize-split pipeline | d5 | d4 | About 3x the base clock |

The divider ratios are the strongest direct measurement because every point uses the
same on-board clock source. MHz values depend on the board's actual IOPLL/VCO state;
the captured run inferred roughly 450 MHz and therefore about 30, 56, and 90 MHz.

Primary evidence is preserved in:

- `silicon/captures/` — raw Vivado ILA CSV exports and their expected-outcome manifest.
- `silicon/evidence/logs/` — successful build and sweep transcripts used for the report.
- `silicon/evidence/reports/` — the original post-route timing report.
- `silicon/bitstream/` — the three programmed `.bit` files and matching `.ltx` probes.
- `SHA256SUMS` — content identities for all committed binary and measurement artifacts.

The older `sweep_*` CSVs are valid captured streams but are not used to establish an
fmax edge because the corresponding run transcript recorded lost ILA observability.
They remain in the manifest as record-preservation checks.

## 3. Rebuild the KV260 bitstreams

Additional requirements:

- AMD Vivado/Vitis 2026.1 with a valid license
- KV260/K26 board files providing `xilinx.com:kv260_som:part0:2.0`
- Device `xck26-sfvc784-2LV-c`

The build wrapper accepts `base`, `p`, `p2`, or `p3`:

```bash
make silicon-build VARIANT=base
make silicon-build VARIANT=p
make silicon-build VARIANT=p2
make silicon-build VARIANT=p3
```

By default it loads `/tools/Xilinx/2026.1/Vivado/settings64.sh` and writes disposable
products beneath `build/vivado/`. Override either location without editing the repo:

```bash
VIVADO_SETTINGS=/opt/Xilinx/Vivado/2026.1/settings64.sh \
ICOSIAN_BUILD_ROOT="$PWD/build/vivado" \
make silicon-build VARIANT=p3
```

Each Tcl entry point may also be invoked directly from any working directory. All source,
top-level, initialization, report, and project paths are derived from `[info script]`.

## 4. Program and capture on a KV260

The measured flow used the on-board FT4232H JTAG interface and a board booted far enough
for the PS clock/PMU to be available. The operator must free interface 0 from `ftdi_sio`
and grant the current user access to the corresponding USB device; the USB bus path is
machine-specific and is intentionally not hard-coded here.

Start `hw_server`, then remove PS-PL isolation and capture the base design:

```bash
source /tools/Xilinx/2026.1/Vivado/settings64.sh
hw_server &
xsdb silicon/scripts/bringup.tcl
vivado -mode batch -nojournal -source silicon/scripts/scan15_capture.tcl
python3 silicon/sim/compare_silicon.py build/silicon/scan15_capture.csv first-light
```

`bringup.tcl` sources the exact generated `silicon/psu/psu_init.tcl` committed with the
record, so programming a committed bitstream does not depend on a forgotten Vivado cache.
`BITF`, `LTXF`, `CSVOUT`, `PSU_INIT`, `VIVADO_SETTINGS`, `ICOSIAN_BUILD_ROOT`, and
`ICOSIAN_RUN_DIR` are supported overrides.

The complete edge sweeps are:

```bash
silicon/scripts/push_sweep.sh
silicon/scripts/narrow_and_sta.sh
silicon/scripts/pipe_sweep.sh
silicon/scripts/pipe3_sweep.sh
```

These commands write new captures and logs under `build/`; they do not overwrite the
committed evidence.

## 5. Human-readable reports

The two project reports supplied with this reproduction are:

- `docs/reports/Icosian_Lattice_Computer_Report.docx`
- `docs/reports/String Mathematics - Silicon Milestones and Roadmap.docx`

They are explanatory records. The executable tests, raw captures, build logs, and hashes
remain the authority for reproducible claims.
