#!/usr/bin/env python3
"""Fail if a clean checkout is missing a declared reproduction input."""

from __future__ import annotations

import subprocess
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
REQUIRED = [
    "Lattice_geometry_generator.py",
    "requirements.txt",
    "sim/generated/carrier_oracle.json",
    "sim/generated/machine_init.hex",
    "tb/test_prime_group.py",
    "compiler/carrier_geometry.py",
    "compiler/lattice_structure.py",
    "compiler/coherence.py",
    "compiler/topo_isa.py",
    "compiler/chip_model.py",
    "silicon/psu/psu_init.tcl",
    "silicon/rtl/scan15_top.sv",
    "silicon/rtl/scan15_top_p.sv",
    "silicon/rtl/scan15_top_p2.sv",
    "silicon/rtl/scan15_top_p3.sv",
    "silicon/captures/manifest.csv",
    "docs/reports/Icosian_Lattice_Computer_Report.docx",
    "docs/reports/String Mathematics - Silicon Milestones and Roadmap.docx",
]
# ⛑ WAS A FOUR-DIRECTORY ALLOWLIST UNTIL 151800Z NOV 26, and that is exactly how 70
#   source files kept absolute /home/huckleberry paths while this gate reported PASS:
#   silicon/guidance/, silicon/rtl/, silicon/coresident/ and sim144/ were never scanned,
#   and sim144/ alone held 51 of them. An allowlist of places to check is a list of
#   places the next directory will not be in. Scan the WHOLE repo and exclude build
#   output instead -- same lesson as the obj_*/ ignore rule.
SKIP_DIRS = {
    ".git", "build", "sim_build", "__pycache__", ".pytest_cache", ".Xil",
    "xsim.dir", "venv", ".venv", ".cache",
}
SKIP_PREFIXES = ("obj_", "od_")
SCANNED_SUFFIXES = {".py", ".sh", ".tcl", ".mk", ".sv", ".v"}
FORBIDDEN = ("/home/user", "/home/huckleberry", "PrimeFramework/Compute Model")


def _sources():
    """Every source file GIT ACTUALLY CARRIES, minus build output.

    ⛔ git ls-files, not rglob: the question this gate answers is "can a CLEAN CHECKOUT
       build", so the working tree is the wrong set. rglob also flagged plate1/*.sh,
       which plate1/.gitignore deliberately excludes -- a file the clone never sees
       cannot break the clone.
    """
    try:
        listed = subprocess.run(
            ["git", "ls-files", "-z"], cwd=ROOT, capture_output=True, text=True, check=True
        ).stdout.split("\0")
    except (OSError, subprocess.CalledProcessError):
        # a `git archive` extraction has no .git; fall back to the tree itself
        listed = [str(p.relative_to(ROOT)) for p in ROOT.rglob("*")]
    for relative in listed:
        if not relative:
            continue
        path = ROOT / relative
        if not path.is_file():
            continue
        parts = Path(relative).parts
        if any(p in SKIP_DIRS or p.startswith(SKIP_PREFIXES) for p in parts[:-1]):
            continue
        if path.resolve() == Path(__file__).resolve():
            continue  # this file spells the forbidden markers out by definition
        if path.suffix in SCANNED_SUFFIXES or path.name == "Makefile":
            yield path


def main() -> int:
    errors = [f"missing {relative}" for relative in REQUIRED if not (ROOT / relative).is_file()]
    scanned = 0
    for path in _sources():
        scanned += 1
        text = path.read_text(errors="replace")
        for marker in FORBIDDEN:
            if marker in text:
                errors.append(f"external path {marker!r} in {path.relative_to(ROOT)}")
    if errors:
        for error in errors:
            print("SELF-CONTAINMENT-ERROR", error)
        return 1
    print(f"SELF-CONTAINMENT-PASS required_files={len(REQUIRED)} scanned={scanned}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
