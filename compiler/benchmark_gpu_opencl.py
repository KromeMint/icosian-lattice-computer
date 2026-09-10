#!/usr/bin/env python3
"""Same one-pass ledger sweep on the installed GPU and NumPy CPU.

This is a measured accelerator comparison, not a Prime silicon claim.  Each
work-item evaluates one candidate of f(x)=x^3-mu*x-1; the host counts sign
changes exactly as the existing benchmark does.
"""
from __future__ import annotations

import time

import numpy as np
import pyopencl as cl
import pyopencl.array as cla


MUS = 2000
SAMPLES = 2000
LO, HI = -3.0, 3.0

KERNEL = r"""
__kernel void ledger(__global const float *mu,
                     __global const float *x,
                     __global uchar *negative) {
    size_t gid = get_global_id(0);
    size_t sample = gid % SAMPLES;
    float xx = x[sample];
    float m = mu[gid / SAMPLES];
    float f = xx * xx * xx - m * xx - 1.0f;
    negative[gid] = (f < 0.0f);
}
"""


def cpu(mu: np.ndarray, x: np.ndarray) -> int:
    vals = x[None, :] ** 3 - mu[:, None] * x[None, :] - 1.0
    return int(np.count_nonzero(np.signbit(vals[:, :-1]) != np.signbit(vals[:, 1:])))


def main() -> None:
    mu = np.linspace(-2.0, 4.0, MUS, dtype=np.float32)
    x = np.linspace(LO, HI, SAMPLES, dtype=np.float32)
    expected = cpu(mu.astype(np.float64), x.astype(np.float64))

    platform = cl.get_platforms()[0]
    device = next(d for d in platform.get_devices() if d.type & cl.device_type.GPU)
    ctx = cl.Context([device])
    queue = cl.CommandQueue(ctx, properties=cl.command_queue_properties.PROFILING_ENABLE)
    program = cl.Program(ctx, KERNEL.replace("SAMPLES", str(SAMPLES))).build()
    mu_d = cla.to_device(queue, mu)
    x_d = cla.to_device(queue, x)
    signs_d = cla.empty(queue, MUS * SAMPLES, dtype=np.uint8)
    kernel = program.ledger
    kernel.set_args(mu_d.data, x_d.data, signs_d.data)

    # Warm up compilation/caches, then measure end-to-end kernel execution and
    # separately the host-side readback + reduction.
    evt = cl.enqueue_nd_range_kernel(queue, kernel, (MUS * SAMPLES,), None)
    evt.wait()
    times = []
    end_to_end = []
    answers = []
    for _ in range(10):
        t0 = time.perf_counter()
        evt = cl.enqueue_nd_range_kernel(queue, kernel, (MUS * SAMPLES,), None)
        evt.wait()
        signs = signs_d.get()
        changes = np.count_nonzero(signs.reshape(MUS, SAMPLES)[:, :-1] !=
                                   signs.reshape(MUS, SAMPLES)[:, 1:])
        times.append((evt.profile.end - evt.profile.start) * 1e-6)
        end_to_end.append((time.perf_counter() - t0) * 1e3)
        answers.append(int(changes))

    print(f"device: {device.name}")
    print(f"work: {MUS*SAMPLES:,} candidates ({MUS} ledgers x {SAMPLES} samples)")
    print(f"answer agreement: cpu={expected} gpu={answers[-1]} -> {expected == answers[-1]}")
    print(f"GPU kernel median: {np.median(times):.4f} ms")
    print(f"GPU kernel throughput: {(MUS*SAMPLES)/(np.median(times)*1e-3)/1e9:.2f} G candidates/s")
    print(f"GPU end-to-end median: {np.median(end_to_end):.4f} ms")

    cpu_times = []
    for _ in range(5):
        t0 = time.perf_counter()
        assert cpu(mu.astype(np.float64), x.astype(np.float64)) == expected
        cpu_times.append((time.perf_counter() - t0) * 1e3)
    cpu_ms = min(cpu_times)
    print(f"CPU NumPy one-pass: {cpu_ms:.4f} ms")
    print(f"GPU kernel / CPU speed ratio: {cpu_ms / np.median(times):.2f}x")
    print(f"GPU end-to-end / CPU speed ratio: {cpu_ms / np.median(end_to_end):.2f}x")


if __name__ == "__main__":
    main()
