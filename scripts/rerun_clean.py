"""Clean rerun of the sealed extension into results/rerun-1/ (the original results/extension/ is left untouched).

Runs the sealed run_cell for every cell and all three arms with the locked venv. Bytecode writing is off
(python -B, PYTHONDONTWRITEBYTECODE=1) and __pycache__ is not read (PYTHONPYCACHEPREFIX points at an empty dir).
"""
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
PKG = os.path.dirname(HERE)
sys.path.insert(0, HERE)

import run_extension as rx  # noqa: E402

OUT = os.path.join(PKG, "results", "rerun-1")


def main():
    problems = rx.integrity.check_seal(PKG)
    if problems:
        sys.exit(f"seal check failed: {problems}")
    if os.path.exists(OUT):
        sys.exit(f"refusing to overwrite {OUT}")
    os.makedirs(OUT)
    progress = os.path.join(OUT, "progress.jsonl")
    for M, N in rx.CELLS:
        res = rx.run_cell(M, N, progress)
        with rx.integrity.open_new(os.path.join(OUT, f"cell-M{M}-N{N}.json")) as fh:
            json.dump(res, fh, indent=1)
        print(json.dumps({"cell": [M, N], "checks": res["checks"]}))


if __name__ == "__main__":
    main()
