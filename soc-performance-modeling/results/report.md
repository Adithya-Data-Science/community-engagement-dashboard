# Synthetic SoC design-space results

All performance values are model predictions, not hardware measurements. The trace contains 120 synthetic jobs.

| Configuration | Mean latency (ms) | P95 (ms) | Miss rate (%) | Busiest resource | Utilization |
|---|---:|---:|---:|---|---:|
| baseline | 5.6553 | 8.1335 | 0.0 | CPU | 23.2% |
| wider_bus | 5.1524 | 7.3782 | 0.0 | CPU | 23.2% |
| faster_memory | 4.9251 | 7.2663 | 0.0 | CPU | 23.2% |
| faster_compute | 4.5444 | 6.9446 | 0.0 | DRAM | 17.4% |
| balanced | 3.3817 | 4.5669 | 0.0 | CPU | 18.6% |

## Interpretation
Compare speedups relative to the baseline. Increased bandwidth matters only if a modeled memory or bus bottleneck contributes materially to end-to-end latency. The single-server abstraction assumes serialized memory and compute requests, fixed cache-hit fractions, no overlap within a job and no power/thermal model. No Android device, silicon, SystemC or gem5 validation was performed.
