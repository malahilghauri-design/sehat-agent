# Claims Ledger: SehatAgent

Measured 12 December 2026 unless a row names another source file.
The triage cases are authored test cases, not patient records.

| Claim | Evidence | Status |
| --- | --- | --- |
| B0 majority class triage accuracy 20/48, held-out 5/12 | `results/comparison.json` | supported |
| B1 score thresholds only accuracy 38/48, held-out 10/12 | `results/comparison.json` | supported |
| P1 shipped rules accuracy 48/48, held-out 12/12 | `results/comparison.json`, `results/results.json` | supported on authored cases |
| P2 without duration or age input accuracy 45/48 | `results/comparison.json` | supported |
| Medicine lookup 20/20, interactions 28/28 | `results/results.json` | supported |
| Education 22/22 correct, coverage 19/22 = 0.864 | `results/results.json` | supported |
| Coordinator routing 14/14 | `results/results.json` | supported |
| Test suite passes 22 tests | local run 12 December 2026 | supported |
| Clinical safety or accuracy on real patients | no patient data, no clinician review recorded | not claimed |
