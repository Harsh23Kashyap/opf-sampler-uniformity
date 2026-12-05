# Baseline fidelity

Written before the baseline ran. The Verdict section was added after the run.

## Reported

- Theorem 4.2 (ePrint 2012/624, PDF page 14): with truly random coins, LazySample (Figure 1) is perfectly indistinguishable from a uniformly random order-preserving function from D to R. On D = [1..M] and R = [1..N] this means each of the C(N, M) order-preserving functions has probability 1/C(N, M).
- Proposition 4.3 (PDF page 15): LazySample makes at most log N + 1 recursive calls.
- The paper reports no experiments, released outputs, logs or checkpoints. The baseline is therefore the smallest run that shows the reported property on a development slice, not a replay.

## Ours

- Sampler: our own implementation of Figure 1 and Figure 2 (`src/opf.py`, `faithful_encrypt`). Coins come from HMAC-SHA256 under a per-key secret, keyed on (d, M, r, N, bit, value) as in Figure 2, then AES-CTR. These are pseudorandom coins, not the truly random coins of Theorem 4.2.
- HG draw: exact, by rejection sampling an integer below C(N, M) and walking the cumulative counts of equation (1). The paper uses the Kachitvichyanukul and Schmeiser sampler with floating point, so our draw has no lambda error term.
- Leaf draw: exact uniform on the leaf window by rejection.
- Development slice: M = 3, N = 6 (20 functions), 2000 keys derived as sha256("dev|i") for i in 0..1999. The evaluation cells and keys in PROTOCOL.md are not touched here.
- Pipeline check on the same slice: pyope 0.2.2 encrypts all 3 plaintexts under each of the 2000 keys; we check decrypt(encrypt(m)) = m and strict order. Its distribution is recorded in the exposure ledger but is not judged here.

## Tolerance

Stated before running. The baseline passes if all of these hold on the development slice:
1. Chi-square goodness of fit of the faithful sampler against uniform over the 20 functions: p at least 0.01.
2. Every one of the 20 functions appears; no cell frequency differs from 1/20 by more than 4 binomial standard errors (4 x sqrt(0.05 x 0.95 / 2000) = 0.0195).
3. Faithful recursion depth is at most ceil(log2 6) + 1 = 4 calls for all 6000 encryptions. We read "log N" in Proposition 4.3 as ceil(log2 N), because ceiling halving of N = 6 gives the range chain 6, 3, 2, 1, which is 4 calls.
4. pyope: 6000 of 6000 round trips correct and 2000 of 2000 functions strictly increasing.

If item 1 or 2 fails, the faithful sampler is wrong and the extension cannot use it as the control until fixed and re-run under an amendment.

## Verdict

Filled after the run, below.

Run on 2026-12-01, receipt `results/receipts/baseline.json.gz`, output `results/baseline/baseline.json`, 1.61 seconds.

1. Faithful chi-square against uniform over 20 functions: p = 0.664 (needed at least 0.01). Pass.
2. All 20 functions present (counts 84 to 119 of 2000); largest deviation from 1/20 is 0.0095, under the 0.0195 limit. Pass.
3. Faithful recursion depth: maximum 4 calls over 6000 encryptions, equal to the bound of 4. Pass.
4. pyope: 6000 of 6000 round trips correct, 2000 of 2000 functions strictly increasing. Pass.

Verdict: within tolerance. Label: actual local execution, development slice only. The faithful sampler is accepted as the control.

Not judged here but logged in the exposure ledger: pyope produced the function (4, 5, 6) 0 times in 2000 keys, where uniform gives 100 in expectation.
