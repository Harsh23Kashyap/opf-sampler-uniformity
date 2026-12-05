# Uniformity check of pyope 0.2.2 against Figure 2 of Order-Preserving Symmetric Encryption

This project tests one public implementation of the order-preserving encryption scheme in Boldyreva, Chenette, Lee and O'Neill, Order-Preserving Symmetric Encryption (EUROCRYPT 2009; IACR ePrint 2012/624, https://eprint.iacr.org/2012/624). Theorem 4.2 of the paper says the Figure 2 sampler, given an exact hypergeometric (HG) sampler, outputs a uniformly random order-preserving function. We checked whether pyope 0.2.2 (MIT, https://pypi.org/project/pyope/) matches that at sizes small enough to enumerate every function.

## Question

At (M, N) = (3, 6), (4, 8) and (5, 10), with 20000 keys per cell, does pyope's distribution over order-preserving functions match uniform, and if not, which code differences from Figure 2 explain the departure?

## Finding

- pyope put 0 of 20000 keys on the zero set Z at each of the 3 cells. Z is the set of functions that a closed-form model of pyope's HG zero branch gives probability 0; it holds 1 of 20, 12 of 70 and 21 of 252 functions.
- On the functions outside Z, pyope departs from that closed-form model (p = 3.5e-220 at (3, 6), below 1e-300 at the other 2 cells). A variant that only labels leaf and inner coin tapes apart fits the model (p = 0.851, 0.850 and 0.285).
- Control: our implementation of Figure 2 as written, with the same keys and coin source, fits uniform at 3 of 3 cells (p = 0.960, 0.930 and 0.386) and puts 1005, 3450 and 1703 of 20000 keys on Z, against uniform values of 0.05, 0.171 and 0.083.

The theorem holds for the algorithm as stated; the departure is in pyope's code. Full numbers are in FINDINGS.md and CLAIMS.md.

## What was reproduced, extended and built

- Reproduced: Theorem 4.2 (uniformity of Figure 2, by chi-square over keys) and the recursion depth bound of Proposition 4.3 (maximum depth 4, 4 and 5, equal to ceil(log2 N) + 1 at 3 of 3 cells), on a sealed protocol.
- Extended and measured: pyope 0.2.2 and a tape-separated variant against uniform and against a closed-form model of pyope's differences.
- Application: the website lets a reader pick a cell and a function, read the counts from all 3 arms beside the uniform and model expectations, pin two functions to compare, and export the evidence.

## Install and run

Needs uv 0.11 or newer, Node 20.19 or newer (Vite 7), and PyPI and npm access once.

```
cd environment && uv sync --frozen && cd ..
environment/.venv/bin/python -m pytest -q tests
environment/.venv/bin/python validate/validate_extension.py results/extension "$(mktemp -d)/validation.json"
```

The sealed run is `environment/.venv/bin/python scripts/run_extension.py` (about 82 s here) and the clean rerun is `environment/.venv/bin/python -B scripts/rerun_clean.py`, which writes `results/rerun-1/`.

Site:

```
cd website
npm ci
npm run build
npm run check
npm run preview
```

`npm run preview` serves `website/dist/` on 127.0.0.1. Set `SITE_BASE` before the build if the host serves the site under a subpath.

## Evidence labels

- Sealed extension run: actual local execution (one run, exit 0).
- validate/validate_extension.py: separately implemented local validation (87 of 87 checks, 6 of 6 planted corruptions rejected).
- results/rerun-1/: clean rerun (every count matched exactly).
- Website: locally QA checked (40 of 40 checks on the third run).
- Hosting: awaiting deployment.

## Limits

- Three tiny cells only (N at most 10). Nothing here covers pyope's default ranges (2^15 into 2^31).
- The closed-form model assumes an exact HG sampler, so the variant's fit says nothing about pyope's floating-point HG accuracy at large N.
- Nothing here bears on the security of a uniformly random order-preserving function.
- Novelty was not searched; these pyope differences may already be reported.
- Not run: the Theorem 3.1 big-jump adversary against pyope.

## Licenses and credits

Our code is MIT (LICENSE). pyope 0.2.2 is MIT and is installed unchanged from PyPI. The paper is CC BY on IACR ePrint. See THIRD_PARTY_NOTICES.md and DATA_AND_LICENSES.md.

Harsh Kashyap built this project with AI coding assistance. It is an independent study and is not affiliated with or endorsed by the paper's authors, Georgia Tech or the pyope maintainers.
