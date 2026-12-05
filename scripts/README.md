# scripts

- `run_baseline.py`: development slice (M=3, N=6, 2000 dev keys), writes results/baseline/ once.
- `run_extension.py`: the sealed run over (3, 6), (4, 8) and (5, 10) with 20000 keys per cell, writes results/extension/. Sealed; do not edit.
- `rerun_clean.py`: calls the sealed run_cell again and writes results/rerun-1/ for the exact-match comparison.

Run each with `environment/.venv/bin/python` from the package root.
