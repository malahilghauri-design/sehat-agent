# Contributing to SehatAgent

## How to contribute

1. Fork the repository and create a branch for your change.
2. Keep the code simple and readable. No extra files, no filler.
3. Add or update tests for any change to an agent.
4. Run the tests and the evaluation before opening a pull request:
   `python3 -m pytest tests/ -q` and `python3 evaluate.py`
5. Do not add API keys, patient data, or external model calls. SehatAgent
   stays fully offline.

## Data changes

- New medicines need a name, use, dose and at least one warning.
- New knowledge base entries need an English and an Urdu answer, keywords
  and a source.
- New triage cases need symptoms, age group, duration and a label that
  follows the documented scoring rules.
