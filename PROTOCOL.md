# Protocol: where pyope 0.2.2 departs from a uniform order-preserving function, and why

## Status at registration

UNRUN; locally frozen on 2026-12-01 by `prt seal` (results/freeze.json). Only the development slice (dev keys, cell M = 3, N = 6) and closed-form model values were seen before the seal; see results/exposure-ledger.md.

## Question

Theorem 4.2 of ePrint 2012/624 says LazySample with truly random coins gives a uniformly random order-preserving function (OPF). pyope 0.2.2 implements the Figure 2 scheme with three code differences. Which of those differences account for pyope's departure from uniform on tiny domains?

## Hypothesis

- H1 (HG zero branch, the mechanism check): pyope's `sample_hgd` returns `in_range.start` on an HG draw of 0, so every OPF whose image misses the left half of some range node is impossible. pyope and pyope_sep put exactly 0 of 20000 keys on that zero set Z; the faithful control puts about |Z|/C(N, M) there.
- H2 (tape label reuse): pyope keys coins on one integer, so plaintext m and midpoint m share coins. pyope fails a fit to the closed-form model of differences 1 and 2 (p < 0.001), and pyope_sep, which differs from pyope only by labelling leaf and inner tapes apart, fits it (p at least 0.001).

## Data

No external data. Inputs are the integers 1..M encrypted into 1..N. Keys are 32-byte values sha256("eval|i") for i in 0..19999. The development slice used sha256("dev|i") for i in 0..1999 and sha256("test|i") in unit tests; no evaluation key was used before the seal.

## Evaluation cohort

Fixed now: cells (M, N) = (3, 6), (4, 8), (5, 10), 20000 evaluation keys per cell, every key run through all three arms. The unit is one key: one key gives one OPF (the tuple of the M ciphertexts). The development slice (dev keys at (3, 6)) was used for the baseline and the design checks before the seal and is not part of the cohort.

## Methods

`scripts/run_extension.py`, sealed. For each cell and key, each arm encrypts 1..M and the resulting tuple is counted. The closed-form model `pyope_ideal_distribution` in `src/opf.py` computes pyope's recursion exactly with exact HG and independent ideal coins, which keeps differences 1 (HG zero branch) and 2 (floor-midpoint leaf halving) and removes difference 3 (tape reuse). Z is the set of OPFs that the model gives probability 0. Arms:
- pyope: pyope 0.2.2 unchanged.
- pyope_sep: pyope with leaf tapes labelled "L" and inner tapes "I". Nothing else changes.
- faithful: our Figure 2 implementation, tape on (d, M, r, N, bit, value), exact HG and exact leaf draw.

## Control

The faithful arm is the strongest equally informed control: same key, same HMAC-SHA256 plus AES-CTR coin source as pyope, and the Figure 2 algorithm as written. It passed the baseline (BASELINE_FIDELITY.md, p = 0.664 at the development slice).

## Primary endpoint

Per cell, two numbers: (a) the count of pyope and pyope_sep keys landing in Z, target 0 of 20000 for both; (b) the chi-square p-values of pyope and pyope_sep against the closed-form model on the cells outside Z, target pyope below 0.001 and pyope_sep at least 0.001. H2 is supported at a cell only if both parts of (b) hold.

## Analysis plan

- Independent unit: one key. Keys are independent PRF instances; no clustering. Arms share keys, so arms are paired, but each test is one-sample goodness of fit, not a paired comparison; no discordant-pair analysis applies.
- Chi-square with pooling: cells whose expected count is below 5 are pooled into one bin (`pooled_gof`); expected counts are rescaled to the observed total.
- Minimum detectable effect and sample size: the precision floor is a per-key chi-square noncentrality of 0.01 (about one third of the 0.027 observed for pyope against the model on the development slice). At alpha 0.001, power is 0.19, 0.83 and 1.00 at 5000, 10000 and 20000 keys for 231 degrees of freedom (the largest cell, (5, 10)); 20000 is the smallest of those that reaches 0.9 at every cell. For Z, the faithful mass |Z|/C(N, M) is 0.05, 0.171 and 0.083 at the three cells, and its standard error at 20000 keys is at most 0.0027, so 0 and the uniform mass are at least 18 standard errors apart.
- Faithful Z check: |observed Z mass minus |Z|/C(N, M)| at most 4 binomial standard errors.
- Equivalence margin for a tie: H2 is a tie at a cell if pyope and pyope_sep both fit (both p at least 0.001).
- Inconclusive: the faithful arm fails uniformity (p < 0.001) at a cell. That cell is then reported as control failure and not scored for H1 or H2.
- Seeds: no random seed; all coins are derived from the listed keys, so the run is deterministic.
- Multiple cells: three cells, two tests each per arm; the alpha of 0.001 per test is kept, and every p-value is reported.

## Secondary measures

- Faithful recursion depth: maximum against ceil(log2 N) + 1 and mean, for Proposition 4.3.
- pyope and pyope_sep chi-square against uniform (both expected to fail because of Z).
- Count tables per arm per cell, kept in the result files.

## Costs

About 720000 encryptions, estimated at 100 s of one CPU core from the baseline rate. No network, no GPU, under 5 MB of output.

## Rerun tolerance

The run is deterministic given the keys and the locked environment. A clean rerun must reproduce every count exactly; any difference is a failure of the environment and is reported, not averaged.

## Failure handling

The runner exits if the seal check fails or `results/extension/` exists. A crash leaves the partial directory and `progress.jsonl` in place; the rerun goes under `AMENDMENT-1.md` into a new run directory with the reason. A cell with a control failure is reported as such. No result is dropped.

## Validation scope

The claims cover pyope 0.2.2 at three tiny cells only. They say nothing about pyope's default ranges (2^15 into 2^31), about the floating-point HG sampler's accuracy at large N (not separated here, because the closed-form model assumes exact HG and pyope_sep fitting it is evidence only at these cells), or about the security of a uniformly random OPF.

## Unrun

- The extension itself: `cd <workspace>/toolkit && python3 -m prt heavy -- ./environment/.venv/bin/python ./scripts/run_extension.py`
- Theorem 3.1 big-jump adversary against pyope (idea 2 in IDEAS.md): no script written.
- Floating-point HG accuracy of pyope at larger N (idea 3): no script written.
- Novelty search for prior reports of these pyope differences: not searched (quick depth).
