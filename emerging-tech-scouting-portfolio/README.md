# Scout | Emerging Technology Scouting & Partnership Portfolio

A reproducible, independent, AI-assisted case study for consumer-device innovation teams. Six real **documented technology capabilities** are combined with clearly hypothetical opportunity assumptions, weighted evaluation, exact pilot portfolio optimization, sensitivity analysis, a browser decision tool, economics and a stage-gated executive recommendation.

**Not affiliated with Samsung or any vendor; no actual outreach, product roadmap, pilot investment, or customer data.**

## Results

- Six documented opportunity hypotheses across mobile/tablet, wearable and smart home.
- Five explicitly defined criteria with source-linked rationale.
- Exact enumeration of 16 feasible baseline portfolios: handwritten input + smart-home setup, **171 combined score points**, **$125k** hypothetical pilot cost, **20 engineer-weeks**. The runner-up scored 169.
- Seven planning scenarios and 1,500 seeded uncertainty iterations. Smart-home setup was selected in 99.8% of these modeled draws; ink in 71.9%. These are sensitivity frequencies, not success probabilities.
- Hypothetical economics show that the modeled smart-home support-cost savings alone do not cover the base pilot cost. User time savings are kept separate from corporate cash flow.
- The recommendation is to validate product utility, privacy, technical viability, economics and partnership diligence through a limited pilot, not to launch or make an investment.

## Run from start to finish

No external Python or Node packages are necessary. Python 3.10+ and Node 22+ recommended.

```bash
python src/portfolio.py
python src/economics.py
python -m unittest discover -s tests -v
node tests/test_engine.mjs

# Run from repository root; serve the local interactive dashboard.
python -m http.server 8000
```

Open **http://localhost:8000/web/**. Choose a precomputed scenario or adjust weight sliders, budget, engineering capacity, privacy limit, risk threshold and surface diversity. The browser solves the same finite optimization locally. The sensitivity chart displays the seeded baseline experiment, not a new simulation on each slider change. Stop the server with Ctrl+C.

## Repositories and evidence

| File | Purpose |
|---|---|
| [data/opportunities.json](data/opportunities.json) | Source URLs, documented capabilities, hypotheses, explicit score rationales, cost/capacity assumptions, partner routes and gates |
| [src/portfolio.py](src/portfolio.py) | Input validation, weighted ranking, exact exhaustive optimizer, seven scenarios, seeded sensitivity |
| [src/economics.py](src/economics.py) | Reproducible low/base/high benefit and support-cost cases |
| [web/](web/) | Local interactive decision dashboard, dependency-free JS engine |
| [results/analysis.json](results/analysis.json) | Complete machine-readable rankings, constraints, portfolios, sensitivity |
| [results/rankings.csv](results/rankings.csv) | All scenario-level rankings |
| [results/portfolios.csv](results/portfolios.csv) | Selected portfolios and constraints |
| [results/sensitivity.csv](results/sensitivity.csv) | Candidate sensitivity frequencies |
| [results/economics.csv](results/economics.csv) | Distinct hypothetical user utility and corporate support-cost mechanics |
| [docs/EXECUTIVE_BRIEF.md](docs/EXECUTIVE_BRIEF.md) | Executive findings, risk controls, partner archetypes and milestones |
| [docs/DATA_DICTIONARY.md](docs/DATA_DICTIONARY.md) | Data provenance, units and assumptions |
| [tests/](tests/) | Python tests and cross-runtime parity |
| [.github/workflows/ci.yml](.github/workflows/ci.yml) | Rebuild results and verify tests |

## Source notes

Public primary documentation is linked per candidate: Google ML Kit digital ink, text recognition and object detection; whisper.cpp; TensorFlow Lite Micro; and Connectivity Standards Alliance Matter. The extracted capability descriptions are paraphrased. Verify vendor documentation and license terms before any real integration.

## Limitations and review

All scores, pilot resources and economic parameters are transparent analyst assumptions rather than actual market research. The optimizer examines small subsets; value is additive and therefore prioritizes total portfolio score, not commercial return. Risk and diversity constraints are modeling choices, not guarantees. Data availability and customer utility require real independent validation. This project was developed with substantial AI assistance; the portfolio owner should reproduce the analysis, challenge the assumptions, modify a scenario and understand the code before describing it as their own project experience.
