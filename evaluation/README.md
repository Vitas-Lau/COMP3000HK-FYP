# Evaluation Plan (RQ2) — URL Risk Checker

This folder will contain the reproducible evaluation of the lightweight URL
checker against simple baselines. **Sprint 0 contains no dataset and no
results**; this document fixes the protocol before any tuning, so that the
final numbers cannot be accused of being chosen after the fact.

> Privacy rule: no evaluation script may visit a live phishing page, submit
> credentials, or store a user-submitted URL. Analysis is performed on
> downloaded, labelled strings only.

## 1. Research question

**RQ2:** How accurate is a lightweight, multi-source URL checker compared with
simple baselines on a public labelled dataset, measured by precision, recall,
F1, false-positive rate (FPR), and error analysis by phishing type?

Sub-questions:

- RQ2a: How much does each evidence source (lexical features, threat-intel
  providers) contribute?
- RQ2b: Which phishing URL archetypes cause false negatives (e.g. IP-literal
  hosts, punycode, deep subdomains, URL shorteners, brand impersonation)?
- RQ2c: What is the latency and "unknown" rate of the combined checker?

## 2. Datasets (to be selected and snapshot-dated)

| Candidate | Labels | Role | Licence / access | Snapshot |
|---|---|---|---|---|
| PhiUSIIL Phishing URL Dataset (UCI) | phishing / legitimate | primary training + test | [VERIFY licence] | [VERIFY date] |
| PhishTank verified URLs | phishing only | external test | free account + API terms | [VERIFY date] |
| OpenPhish feed | phishing only | external test | feed terms | [VERIFY date] |
| URLhaus (abuse.ch) | malware URLs | negative control / error analysis | CC BY 4.0 [VERIFY] | [VERIFY date] |
| Tranco top sites | legitimate | hard negatives | research list | [VERIFY list ID] |

Rules:

1. Record the exact download date and, where available, a dataset version or
   list ID. A result without a snapshot date is not reportable.
2. Never mix snapshots from different dates in one train/test split.
3. De-duplicate by registered domain and by exact URL before splitting, so
   near-identical URLs cannot leak across train and test.
4. Do not hand-label live phishing pages. Use the dataset's labels.

## 3. Splitting protocol

- **Temporal split** where timestamps exist: train on earlier URLs, test on
  later ones. This simulates deployment and exposes concept drift.
- **Stratified random split** only as a secondary, comparability experiment;
  report both if they disagree.
- Group by registered domain so subdomains of the same site stay in one split.
- Fix the random seed and record it in the results file.

## 4. Baselines

| ID | Baseline | Purpose |
|---|---|---|
| B0 | Static blocklist lookup only | Lower bound; shows why reputation alone is insufficient. |
| B1 | Hand-written lexical rules (length, digits, hyphens, subdomain depth) | Interpretable heuristic baseline. |
| B2 | Logistic regression on lexical features | Simple, explainable statistical baseline. |
| B3 | Gradient boosting (XGBoost / LightGBM) on the same features | Strong tabular baseline. |
| B4 | Threat-intel providers only, no lexical analysis | Measures provider coverage. |
| B5 | Proposed fused checker (lexical + providers) | The system under test. |

B2/B3 must use the same feature extractor and the same splits as B5. Any
feature available only to B5 must be reported separately so the comparison is
fair.

## 5. Metrics

Primary:

- Precision, recall, F1 for the phishing class.
- False-positive rate (legitimate URLs flagged) — the metric that destroys
  user trust fastest.
- Coverage: proportion of inputs for which a verdict other than `unknown` is
  returned.

Secondary:

- PR-AUC (preferred over ROC-AUC under class imbalance).
- Calibration of the 0–100 score (reliability curve; Brier score).
- Latency p50 / p95, including provider timeouts.
- Per-archetype recall: IP-literal host, punycode/mixed script, long URL,
  many subdomains, hyphenated brand, URL shortener, credential-path keywords.

## 6. Error analysis

For every false negative and a random sample of false positives, record:

- the triggered reasons (message keys), not the full URL;
- the phishing archetype;
- whether a provider returned `unavailable` during the check.

Report counts by archetype and a short qualitative discussion. Do not paste
live malicious URLs into the report; use a redacted form
(`hxxps://example[.]tld/path`).

## 7. Reproducibility checklist

- [ ] Dataset snapshot date and checksum recorded.
- [ ] Split file committed (URLs hashed if the licence requires it).
- [ ] Random seed recorded.
- [ ] `python -m evaluation.run_baselines` reproduces every table row.
- [ ] Results written to `evaluation/outputs/results.csv` (git-ignored).
- [ ] Report tables generated from the CSV, not typed by hand.

## 8. Planned file layout

```
evaluation/
  README.md            # this protocol
  datasets.md          # snapshot dates, licences, checksums
  run_baselines.py     # B0-B4
  run_system.py        # B5
  metrics.py           # precision/recall/F1/FPR, bootstrap CIs
  error_analysis.py    # archetype tagging and counts
  outputs/             # generated, git-ignored
```
