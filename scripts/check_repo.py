#!/usr/bin/env python3
"""Fail if a clean checkout is missing a declared reproduction input."""

from __future__ import annotations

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
SCANNED = [
    ROOT / "silicon" / "scripts",
    ROOT / "silicon" / "sim",
    ROOT / "sim",
    ROOT / "compiler",
]
FORBIDDEN = ("/home/user", "/home/huckleberry", "PrimeFramework/Compute Model")


def main() -> int:
    errors = [f"missing {relative}" for relative in REQUIRED if not (ROOT / relative).is_file()]
    for directory in SCANNED:
        for path in directory.rglob("*"):
            if not path.is_file() or path.suffix not in {".py", ".sh", ".tcl", ".mk"} and path.name != "Makefile":
                continue
            text = path.read_text(errors="replace")
            for marker in FORBIDDEN:
                if marker in text:
                    errors.append(f"external path {marker!r} in {path.relative_to(ROOT)}")
    if errors:
        for error in errors:
            print("SELF-CONTAINMENT-ERROR", error)
        return 1
    print(f"SELF-CONTAINMENT-PASS required_files={len(REQUIRED)}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
