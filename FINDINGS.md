# Findings

Paper: Boldyreva, Chenette, Lee and O'Neill, Order-Preserving Symmetric Encryption (EUROCRYPT 2009; ePrint 2012/624). Implementation tested: pyope 0.2.2 (MIT, from PyPI). Depth: quick. Evidence: one sealed run (actual local execution), a separately implemented local validation that passed 87 of 87 checks, and a clean rerun that matched every count exactly.

## Primary result

pyope 0.2.2 never produces the order-preserving functions its HG zero branch rules out, and once its tape label reuse is removed, its output fits a closed-form model of its other two code differences. Both hold at 3 of 3 cells.

- (a) Keys landing in the zero set Z (the functions that the closed-form model gives probability 0): pyope 0 of 20000 and the tape-separated variant 0 of 20000, at each of (M, N) = (3, 6), (4, 8) and (5, 10). Z holds 1 of 20, 12 of 70 and 21 of 252 functions.
- (b) Chi-square against the closed-form model on the functions outside Z: pyope p = 3.5e-220 at (3, 6) and below 1e-300 (printed as 0) at (4, 8) and (5, 10). The tape-separated variant, which differs from pyope only by labelling leaf and inner coin tapes apart, gives p = 0.851, 0.850 and 0.285 (19, 58 and 231 bins).
- The sealed targets were 0 keys in Z for both arms, pyope p below 0.001 and the variant p at least 0.001. All were met at 3 of 3 cells, so H1 (the HG zero branch empties Z) and H2 (coin reuse between a plaintext and an equal midpoint causes the remaining misfit) are supported at these three cells.

## Control

The faithful arm is our implementation of Figure 2 as written, using the same keys and the same HMAC-SHA256 plus AES-CTR coin source as pyope.

- Against a uniform distribution over all order-preserving functions (Theorem 4.2): p = 0.960, 0.930 and 0.386 at the three cells (20, 70 and 252 bins). There was no control failure at any cell.
- Mass on Z: 1005, 3450 and 1703 of 20000 keys (0.0503, 0.1725, 0.0852), compared with the uniform values 0.05, 0.171 and 0.083. All three are within 4 binomial standard errors.
- Recursion depth (Proposition 4.3): the maximum was 4, 4 and 5, equal to ceil(log2 N) + 1 at 3 of 3 cells. The means were 2.97, 3.32 and 3.75.

So the theorem holds for the algorithm the paper states. The departure comes from pyope's code.

## What failed

No sealed target failed, and no amendment was needed. pyope and the tape-separated variant both fail uniformity (p printed as 0 at all 3 cells), which the protocol expected because both put no mass on Z.

## Validation and rerun

- The validator, which imports no producer module, rebuilt the closed-form model from PROTOCOL.md and the pyope 0.2.2 source using exact fractions. It passed 87 of 87 checks and rejected 6 of 6 planted corruptions.
- The clean rerun, in the same locked environment with no cached bytecode, matched all 92, 242 and 788 leaf fields of the three cell files and 30 of 30 progress rows. Only wall-clock timestamps were excluded.
- Not independently recomputed: the faithful depth maximum and mean, because per-key depths are not in the raw output. The validator checked only that they are consistent with the ceil(log2 N) + 1 bound.

## Limits

- Three tiny cells only (N at most 10). Nothing here covers pyope's default ranges (2^15 into 2^31).
- The closed-form model assumes an exact HG sampler. The fit of the variant is evidence about the HG zero branch, leaf halving and tape reuse at these cells, not about the accuracy of pyope's floating-point HG sampler at large N.
- These results say nothing about the security of a uniformly random order-preserving function, which the paper itself treats separately.
- Novelty was not searched. We do not know whether these pyope differences have already been reported.

## Unrun

- Theorem 3.1 big-jump adversary against pyope: no script written.
- Floating-point HG accuracy of pyope at larger N: no script written.
- Novelty search for prior reports of these pyope differences: not searched (quick depth).
