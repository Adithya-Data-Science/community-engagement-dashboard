# Data dictionary

The data file is manually curated from public technical documentation. It contains no proprietary, personal or partner records. Source claims and other fields are intentionally separated.

| Field | Type / unit | Interpretation |
|---|---|---|
| id | unique string | Candidate key |
| name, surface, technology | strings | Specific proposed use case, product surface, enabling technology |
| source_url | HTTPS | Public documentation link |
| documented_capability | paraphrased text | What the referenced public material describes |
| hypothesis | text | Proposed workflow, not a real product or customer finding |
| scores | 1–5 numbers | Subjective analyst ratings for five dimensions |
| rationale | strings per criterion | Explanation for each assumed rating |
| cost_kusd | integer $000 | Hypothetical pilot cost |
| engineer_weeks | integer person-weeks | Hypothetical engineering capacity |
| sensitive | boolean | Analyst risk classification for pilot constraints; not legal/privacy assessment |
| route / partner_hypothesis | text | Proposed collaboration archetype, no actual engagement |
| gate_metric / risk_control | text | Proposed measurable thresholds and mitigations, not achieved results |

Results: individual weighted score 0–100; portfolio points are sums, not percentages; inclusion_share and top_rank_share are fractions of seeded sensitivity runs, not commercial probabilities. Economics: pilot cost and support cost avoided are USD; time savings are hours of hypothetical user benefit, not monetized company revenue. Empty CSV cells mean not applicable, not zero.
