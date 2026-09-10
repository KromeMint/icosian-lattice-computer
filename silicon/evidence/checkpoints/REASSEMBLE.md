# post_route_n8.dcp — split across two parts

The N=8 post-route design checkpoint is **112,051,705 bytes**, over GitHub's
104,857,600-byte hard limit for a single file. gzip -9 only reaches 106,320,164 —
a `.dcp` is already a deflate container, so compression does not save it.
It is therefore committed in two parts.

## Rejoin

    cat post_route_n8.dcp.part0 post_route_n8.dcp.part1 > post_route_n8.dcp
    sha256sum post_route_n8.dcp        # must equal the value below

    0e4dba30aa3c3d03822bd6d2177a57a6c5e7a9a3e0a008ee7d9be71f3fea8a5b  post_route_n8.dcp

Or run `make dcp` from the repository root, which rejoins **and verifies**.

## What it is, and what it is not

A post-route checkpoint is an **output** of implementation, not an input to it.
Reproduction does not need it — `silicon/scripts/scan15_build_simd.tcl` regenerates
the design from source. It is here as **evidence**: open it in Vivado and re-derive
the timing and utilisation numbers in `silicon/evidence/reports/sta_n8.rpt` and
`util_n8_impl.rpt` without repeating a 40-minute place-and-route.
