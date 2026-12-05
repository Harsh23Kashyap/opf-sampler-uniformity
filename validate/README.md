# validate

`validate_extension.py` checks a results folder without importing src/ or scripts/. It rebuilds the closed-form model from PROTOCOL.md and the pyope 0.2.2 source with exact fractions, recomputes every count and p-value, checks the seal hashes and confirms that planted corruptions are rejected.

Usage: `environment/.venv/bin/python validate/validate_extension.py [results_dir] [out_json]`. On results/extension/ it passed 87 of 87 checks and rejected 6 of 6 corruptions.
