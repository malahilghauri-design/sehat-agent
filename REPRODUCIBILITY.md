# Reproducibility: SehatAgent

- Python 3.12.3 on the measurement machine, 12 December 2026.
- Runtime dependency is pinned in `requirements.txt` (Flask 3.1.3).
  The comparison figure used matplotlib 3.11.2.
- Full evaluation: `python3 evaluate.py`, writes
  `results/results.json` and `results/results.csv`.
- Triage comparison: `python3 scripts/run_comparison.py`, writes
  `results/comparison.json` and `results/comparison.png`.
- Held-out split: 48 authored cases shuffled with seed 42, first 12
  held out, exactly as in `evaluate.py`.
- Tests: `python3 -m pytest tests/ -q`, 22 passed on
  12 December 2026.
- Data files are local JSON in `data/`. No external service, no
  patient data, no stored user data.
