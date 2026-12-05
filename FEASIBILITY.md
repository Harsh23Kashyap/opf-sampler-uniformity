# Feasibility

## Tools

- uv 0.11.31 (Homebrew), CPython 3.12.13 chosen by uv from `requires-python = ">=3.12,<3.13"`.
- Pinned in `environment/pyproject.toml`, locked in `environment/uv.lock` (sha256 8bffc7c3e94dcafc5ff60f2da0c3ee7c0cadaa509bddd192b343363ba6736caa): pyope 0.2.2, cryptography 44.0.2, six 1.17.0, numpy 2.2.6, scipy 1.15.3, pytest 8.3.5.
- Input revision: pyope-0.2.2-py2.py3-none-any.whl, sha256 45f71fdc1b3a4b6c97232be71d6b05218bf09d84bf2dc5ec09f76038fbbf1c61. The cached copy in `cache/pip/` and the hash in uv.lock match.
- Paper: ePrint 2012/624 PDF, sha256 38daaa6213af8ba2016d12c7ca742719d02e4b3bba0c18376f99c5a141a5ad42.

## Install commands used

```
cd environment
uv lock
uv sync
.venv/bin/python -c "import pyope, cryptography, scipy"
```

## Preflight

- Import check: pyope, cryptography 44.0.2 and scipy 1.15.3 imported.
- Unit tests: `environment/.venv/bin/python -m pytest -q tests`: 10 passed in 3.79 s.
- Baseline (development slice, 2000 keys at M = 3, N = 6, two arms): 1.61 s wall time.
- Extension estimate: 20000 keys x 3 arms x 12 encryptions per key across the three cells is 720000 encryptions; at the baseline rate (12000 encryptions in 1.61 s) about 100 s. Not run.
- No network, credentials, GPU or data download needed at run time.
