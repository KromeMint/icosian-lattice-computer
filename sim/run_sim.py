#!/usr/bin/env python3
"""Build and run the cocotb regression on Verilator."""

import shutil
import tempfile
import xml.etree.ElementTree as ET
from pathlib import Path

from cocotb.runner import get_runner


HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
RESULTS = HERE / "build"
# GNU Make (used by Verilator) refuses working directories containing spaces.
# The ordered source location includes "Compute Model", so only disposable
# compiler products live in the system temporary area.
BUILD = Path(tempfile.gettempdir()) / "prime-rtl-emulation-verilator"


def main() -> None:
    RESULTS.mkdir(parents=True, exist_ok=True)
    BUILD.mkdir(parents=True, exist_ok=True)
    rtl_source = BUILD / "prime_group_tick.sv"
    shutil.copy2(ROOT / "rtl" / "prime_group_tick.sv", rtl_source)
    runner = get_runner("verilator")
    runner.build(
        sources=[rtl_source],
        hdl_toplevel="prime_group_tick",
        build_dir=BUILD,
        always=True,
        waves=True,
    )
    result_path = runner.test(
        test_module="tb.test_prime_group",
        hdl_toplevel="prime_group_tick",
        build_dir=BUILD,
        test_dir=ROOT,
        results_xml=str(RESULTS / "results.xml"),
        waves=True,
    )
    # The runner API returns normally even when the HDL regression fails.
    # Parse JUnit ourselves so Make can never print a false success.
    suite = ET.parse(result_path).getroot()
    failures = len(suite.findall(".//failure"))
    errors = len(suite.findall(".//error"))
    if failures or errors:
        raise SystemExit(f"RTL regression failed: {failures} failure(s), {errors} error(s)")

    for source in (HERE / "dump.fst", HERE / "dump.vcd", BUILD / "dump.fst", BUILD / "dump.vcd"):
        if source.exists():
            shutil.move(str(source), RESULTS / source.name)


if __name__ == "__main__":
    main()
