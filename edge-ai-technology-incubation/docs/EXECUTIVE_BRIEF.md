# Executive decision brief: Edge Ink

**Decision requested:** approve a limited, independently measured device pilot, not a commercial launch or investment. This is an independent AI-assisted portfolio case; it is not affiliated with Samsung or any real partner.

## Problem and product opportunity

For short numeric inputs on a phone/tablet, handwriting can be more convenient when a pen is already in use or network access is intermittent. A small local recognition component could propose a digit, which the user can confirm or replace manually. Avoid sending handwriting to a server. Start with numeric note tags and quantity entry; exclude passwords, financial transactions, clinical or other safety-critical inputs. The prototype recognizes a single digit (0–9), not text, words, camera OCR or stroke sequences.

Mobile digital ink is an established competitive capability: Google ML Kit documents offline Android/iOS recognition for full handwriting and gestures. That means this idea is **not** a claim of market novelty. The specific hypothesis is that a narrowly scoped 8×8 digit recognizer can be tiny, testable, private by design and suitable for specialized offline workflows. Compare it with native keyboards, existing handwriting engines and manual entry in the pilot; if existing tools meet needs, integrate rather than build.

## Evidence and progression

- Public proxy: 1,797 examples of 8×8 grayscale digits; stratified 1,078 train / 359 validation / 360 exploratory test. Training augmented with up/down/left/right shifts; no test rows used to fit coefficients, tune thresholds or select candidate. However, initial test metrics informed later design iterations, so the reused final test is **exploratory**, not independent validation.
- Initial quantized logistic model: 95.6% clean accuracy, 39.2% shifted. Augmented linear model: 86.9% clean, 78.3% shifted; the improvement was insufficient.
- Selected compact ReLU MLP (48 hidden units) with shifted training and int8 weights: 97.8% clean accuracy (352/360), 96.4% one-pixel shift, 92.8% noise stress. The float32 model achieved 98.1%. Quantized JSON 14,400 bytes, 79.6% smaller than float JSON (70,715 bytes). Bias/scales still float; this is weight quantization, not full integer execution.
- At the validation-selected 0.84 confidence threshold, 347/360 were accepted (96.4% coverage), 343/347 accepted predictions correct (98.8%). The model is not calibrated. A user must confirm every prediction.
- Node runtime benchmark: 5,000 repeated local calls, about 0.007 ms p95 on the recorded desktop runtime. Not a phone benchmark, network benchmark, energy estimate or UI latency.
- All prototype gates passed on the reused public test. The 95% Wilson interval for clean accuracy is approximately 95.7–98.9%; adaptive experimentation and dataset limitations mean it is descriptive, not confirmatory.

## Commercial validation

The business model uses hypothetical avoided cloud invocation cost, not actual Samsung data, a revenue forecast, TAM or customer research. It excludes device integration, energy, support, taxes and incremental revenue except the assumed pilot and maintenance costs. No cloud saving exists if an existing feature is already offline. See [business scenarios](../results/business-scenarios.csv).

| Scenario | Year-1 avoided cost | Year-1 pilot + maintenance | Net avoided cost |
|---|---:|---:|---:|
| Low | $144 | $80,000 | -$79,856 |
| Base | $25,920 | $80,000 | -$54,080 |
| High | $720,000 | $80,000 | +$640,000 |

Base scenario requires about 92,593 active adopters to break even at the assumed request frequency and unit economics, versus 30,000 assumed adopters. Therefore **do not justify commercialization on cost savings alone**. Test willingness to use the feature, completion time, error correction, accessibility and preference versus offline competitors. Replace every assumed input with research before any funding beyond the pilot.

## Build, partner, license, or stop?

| Route | Technical evidence | Business/roadmap consideration | Next action |
|---|---|---|---|
| Internal prototype | Measured public-proxy gates and local demo | Integration, ownership, device testing and support unknown | Restrict to small device pilot |
| University collaboration | Academic research could test domain shift and usability | Negotiate data consent, ownership and publication terms | Draft research scope and methods; no collaboration claimed |
| Startup / vendor partnership | Existing offline engines demonstrate competing capability | Validate license, device compatibility, total cost, privacy and IP | Request a controlled benchmark against use case |
| Acquisition / investment | No validated differentiated capability or deal evidence | No real target or valuation; high diligence burden | Do not pursue on present evidence |
| No-go | Existing keyboard/engine may already solve need | Avoid unnecessary development | Stop if pilot does not show meaningful incremental benefit |

## Stage-gated plan (proposed; not completed)

| Phase | Milestone / owner role | Success criteria | Decision |
|---|---|---|---|
| Weeks 1–2 | UX/research: define tasks, recruit consented participants, approve protocol | Signed-off privacy review; independent held-out capture set & baseline | Proceed only with consent and test plan |
| Weeks 3–4 | ML/device engineers: integrate local inference on two target phones/tablets | ≥95% clean independent accuracy; ≥98% accepted accuracy at ≥80% coverage; shift ≥85%; no network calls; p95 <100 ms end-to-end; payload <16 KB | If any fail, iterate or stop |
| Weeks 5–6 | UX/product: compare with keyboard/native ink using randomized task order | Faster median completion without worse error rate; report uncertainty and accessibility/access needs | Proceed only if incremental value |
| Week 7 | Strategy/finance: validate adoption, cost, maintenance, vendor alternatives | Document verified unit economics, licensing risks, assumptions and sensitivity | Build/partner/license/no-go |
| Week 8 | Program lead: executive review | Demo, scorecard, evidence, open risks, next budget and accountable owners | Explicit go/no-go |

## Risks and mitigations

| Risk | Impact | Mitigation | Owner role |
|---|---|---|---|
| Dataset differs from actual stylus input | High | Independent device corpus, user-separated evaluation and realistic drawing tasks | Research |
| Misrecognition of a digit | High | Require user confirmation and easy correction; exclude high-stakes workflows | UX |
| Overconfidence / unknown calibration | High | Calibrate only on new validation data; track accepted errors and coverage | ML |
| Model drift / device variation | Medium | Validate on multiple screen sizes, input styles and hardware; version artifacts | Device |
| Privacy and consent | High | No inference upload; avoid telemetry; obtain permission for any collected pilot data | Privacy |
| Existing products already solve problem | High | Benchmark competitive offline engines and manual entry | Product |
| Cost assumptions wrong | High | Replace assumptions with verified internal usage and cost; stop if value absent | Finance |
| IP, licensing or partnership restrictions | High | License review and formal agreement before external data or code sharing | Legal |

No private research data, trade secrets, hardware claims, partner commitments or customer interviews are included.
