# Environment setup

Needs uv (0.11 or newer) and network access to PyPI once.

```
cd environment
uv sync --frozen
.venv/bin/python -m pytest -q ../tests
```

`uv sync --frozen` installs exactly the versions and hashes in `uv.lock`, including pyope 0.2.2 (MIT). uv downloads CPython 3.12 if none is present. All scripts run with `environment/.venv/bin/python` from the package root, for example `environment/.venv/bin/python scripts/run_baseline.py`. Heavy runs go through the toolkit's `prt heavy` wrapper.
