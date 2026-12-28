# Edge Ink: Emerging Technology Incubation & Acceleration

**Independent, AI-assisted portfolio proof of concept** exploring a compact, offline handwritten-digit recognition component for consumer mobile devices. It combines technical research, prototype development, measurable evaluation, commercial scenario analysis, risk mitigation and a stage-gated product roadmap. Not affiliated with Samsung, and not a production mobile app.

## Executive result

| Metric | Initial int8 logistic | Final int8-weight MLP |
|---|---:|---:|
| Clean test accuracy | 95.6% | 97.8% |
| Shift stress (1-pixel right) | 39.2% | 96.4% |
| JSON artifact size | 2,516 B | 14,400 B |
| Final accepted accuracy | — | 98.8% at 96.4% coverage |

The selected float32 model had 98.1% accuracy and a 70,715-byte JSON artifact. Int8 weights reduced its serialized payload by **79.6%**, with a 0.28 percentage-point accuracy loss. This is weight quantization, not integer-only inference. All final proxy gates passed, but the original test informed later design changes, so the final reused test is explicitly exploratory. **Advance only to independent device/user validation, not launch.**

A local JavaScript demo classifies digits without sending inputs to an external server. It rejects blank inputs and flags low confidence; every predicted digit requires review. The reference data is 8×8 digit imagery, not actual touchscreen trajectories or photographs. Phone latency and battery usage have not been measured.

## Run from start to finish

Python 3.12 and Node.js 22+ recommended. The demo itself has no npm dependencies.

```bash
python -m venv .venv
# Windows PowerShell: .\.venv\Scripts\Activate.ps1
# macOS/Linux: source .venv/bin/activate
python -m pip install -r requirements.txt

# Train candidates, validation-only model/threshold selection, export weights, evaluate
python src/experiment.py

# Reproduce commercialization scenarios and run verification tests
python src/business_case.py
python -m unittest discover -s tests -v
node tests/test_inference.mjs --write

# Serve the committed browser prototype
python -m http.server 8000 --directory web
```

Open **http://localhost:8000** in your browser. Draw a digit in the grid or load a held-out example, then select Recognize digit. Start the demo with the existing committed artifacts without retraining if desired. The static assets load from your local server; recognition uses JavaScript in the browser with no server-side inference, image upload or external calls. Stop the local server with Ctrl+C.

## Research workflow

1. Define a specific consumer-device use case, competitors and product hypotheses.
2. Load public data from scikit-learn; stratify into train, validation and exploratory test sets.
3. Evaluate a majority baseline, logistic variants and shallow neural networks. Select model and threshold from validation data using clean and shifted inputs.
4. Evaluate efficiency, clean accuracy, macro-F1, selective accuracy, robustness and uncertainty; compare float serialization with symmetric int8 weights.
5. Document two failed attempts: starting logistic and shift-augmented logistic. Improve robustness with a compact MLP. Disclose adaptive test reuse.
6. Export a versioned JSON model; run browser inference, verify equivalence with Python and benchmark pure JavaScript.
7. Quantify illustrative business economics, assess build/partner/license/no-go routes and define milestones, owners and risks.
8. Stop at a restricted pilot recommendation until independent device, user and economics evidence exists.

## Repository map

| Path | Purpose |
|---|---|
| [src/experiment.py](src/experiment.py) | Training, validation, evaluation, quantization and export |
| [src/business_case.py](src/business_case.py) | Reproducible hypothetical product scenario analysis |
| [web/](web/) | Standalone browser proof of concept, model, example inputs, metrics |
| [results/metrics.json](results/metrics.json) | Final exploratory metrics, decision gates, split counts, validation sweep, platform |
| [results/initial-metrics.json](results/initial-metrics.json) | Original logistic experiment |
| [results/augmentation-logistic-metrics.json](results/augmentation-logistic-metrics.json) | Intermediate failed alternative |
| [results/model-comparison.csv](results/model-comparison.csv) | Baseline vs selected float and quantized model |
| [results/confusion-matrix.csv](results/confusion-matrix.csv) | Exploratory test confusion matrix |
| [results/js-benchmark.json](results/js-benchmark.json) | Measured local JavaScript inference timing |
| [results/business-scenarios.csv](results/business-scenarios.csv) | Transparent low/base/high hypothetical economics |
| [docs/EXECUTIVE_BRIEF.md](docs/EXECUTIVE_BRIEF.md) | Executive case, options, milestones, risks, recommendation |
| [docs/SOURCES.md](docs/SOURCES.md) | Source citations, dataset attribution and limitations |
| [tests/](tests/) | Python validation and JS/Python numerical parity |
| [.github/workflows/ci.yml](.github/workflows/ci.yml) | CI workflow for regenerating and testing |

## Next steps and limitations

- A small public proxy cannot establish real-device product readiness. Collect consented independent touch/stylus samples, evaluate by user, and measure latency, battery, correction effort and accessibility against native input.
- Confidence is uncalibrated. Include a confirmation step, and avoid high-stakes numeric uses.
- The MLP optimizer reached its maximum iteration setting; validation and exploratory test performance are reported rather than claiming convergence. Benchmark timings vary by machine.
- Business scenarios are hypothetical and assume an existing cloud cost can be displaced. Base economics are negative; no real partner, M&A target, customer demand, or cost savings is asserted.
- Source code and documentation were developed with substantial AI assistance; the portfolio owner should review, reproduce and understand each component before describing their own contribution in an interview.
