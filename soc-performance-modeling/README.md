# Smartphone SoC Performance Modeling Lab

AI-assisted research portfolio prototype, not Samsung hardware or proprietary data.

## Goal

Explore the impact of compute capacity, interconnect bandwidth and memory bandwidth on mobile-style CPU, GPU, NPU and ISP workloads. A C++17 discrete-event model uses ordered stage dependencies and first-come first-served single-server resources. Python generates reproducible workloads, runs design-space sweeps, and reports mean/p95 latency, queuing, deadline misses and resource utilization.

## Quick start

Requirements: Python 3.10+ and a C++17-capable g++ compiler (Linux, macOS with g++, or WSL).

```bash
python run.py
python -m unittest discover -s tests -v
```

No Python packages, Android device, accounts or external datasets are needed. The application generates all files in data/ and results/. The build directory is disposable.

## Architecture

```
Synthetic frame/application arrivals -> dependency stages
   -> effective cache misses -> shared bus -> DRAM -> CPU/GPU/NPU/ISP
   -> per-job completion latency -> design-space report
```

The event queue processes the next ready stage at its arrival time; each resource maintains a next-free timestamp. Stages are sequential within each job, and different jobs may contend for shared resources or execute simultaneously on different resources. Off-chip byte traffic is approximated as bytes × (1 - cache-hit fraction). Model rates are expressed in cycles/us (compute) and bytes/us (bandwidth; decimal MB/s). The workload trace contains 40 frame intervals, each with camera, graphics and application tasks. The synthetic rates and trace parameters are illustrative, not values for specific silicon.

## Results and validation

See [the design-space report](results/report.md) and [summary CSV](results/summary.csv). The baseline p95 was 8.1335 ms; the balanced configuration had a simulated p95 of 4.5669 ms, about 43.9% lower. The model tests check a hand-calculated two-job scenario, deterministic output, utilization bounds, queuing and a bandwidth monotonicity example. Run the commands above to reproduce all results.

## Files

- src/soc.cpp: C++ trace-driven discrete-event model.
- run.py: trace generator, compiler driver, parameter sweep and report generation.
- data/workloads.csv: synthetic workload trace.
- tests/test_model.py: automated analytical and reproducibility tests.
- results/: simulation output, per-job traces, utilization and summary.

## Limitations and next steps

This is an abstraction, not a cycle-accurate smartphone simulator. Cache behavior is an aggregate miss fraction, not a modeled cache hierarchy. There is no coherence, out-of-order execution, DRAM bank timing, thermal/power model, real Android trace, Perfetto measurement, SystemC or gem5 integration, or silicon validation. Real device profiling would require appropriate hardware and tools; the next step would be to map measured workload stages and calibrate the model against holdout traces. Results must not be presented as device measurements.
