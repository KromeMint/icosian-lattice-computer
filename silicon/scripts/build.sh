#!/usr/bin/env bash
# Rebuild one KV260 bitstream from a clean checkout.
set -euo pipefail

SCRIPT_DIR=$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd)
REPO_ROOT=$(cd -- "$SCRIPT_DIR/../.." && pwd)
VARIANT="${1:-p3}"
VIVADO_SETTINGS="${VIVADO_SETTINGS:-/tools/Xilinx/2026.1/Vivado/settings64.sh}"
BUILD_ROOT="${ICOSIAN_BUILD_ROOT:-$REPO_ROOT/build/vivado}"

case "$VARIANT" in
  base) tcl=scan15_build.tcl ;;
  p)    tcl=scan15_build_p.tcl ;;
  p2)   tcl=scan15_build_p2.tcl ;;
  p3)   tcl=scan15_build_p3.tcl ;;
  *) echo "usage: $0 {base|p|p2|p3}" >&2; exit 2 ;;
esac

if [[ ! -r "$VIVADO_SETTINGS" ]]; then
  echo "Vivado settings not found: $VIVADO_SETTINGS" >&2
  echo "Set VIVADO_SETTINGS to your Vivado settings64.sh." >&2
  exit 2
fi
source "$VIVADO_SETTINGS"
mkdir -p "$BUILD_ROOT/logs"
export ICOSIAN_BUILD_ROOT="$BUILD_ROOT"
vivado -mode batch -nojournal -log "$BUILD_ROOT/logs/${VARIANT}.log" \
  -source "$SCRIPT_DIR/$tcl" | tee "$BUILD_ROOT/logs/${VARIANT}.out"
