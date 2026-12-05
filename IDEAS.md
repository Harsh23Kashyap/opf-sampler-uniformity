# Ideas

## Candidates

1. Decompose pyope's departure from a uniform order-preserving function into its three code differences (HG zero branch, leaf halving, tape label reuse), using exact enumeration at tiny M and N and a closed-form model of the first two. Chosen.
2. Run the Theorem 3.1 big-jump adversary against pyope and against our Figure 2 implementation at N < t^floor(M/4), and check whether pyope's bias raises the adversary's advantage above that against a uniform OPF.
3. Measure how the HG floating-point sampler in pyope (32-bit coin draws, Stirling log-factorials) shifts the HG distribution compared with the exact draw, the lambda term of Theorem 5.3, at moderate N.

## Novelty check

Not searched (quick depth). The closest paper met in the reading is the source paper itself, ePrint 2012/624, whose Theorem 4.2 states uniformity for Figure 1 and whose section 5.2 states the Figure 2 tape labels. Whether anyone has reported these pyope differences is unknown.

## Chosen hypothesis

At three cells (M, N) = (3, 6), (4, 8), (5, 10) with 20000 fresh keys each:
- H1 (HG zero branch): pyope and the tape-separated variant put exactly 0 mass on the set of functions that the closed-form model gives probability 0; the faithful control puts about |Z|/C(N, M) there.
- H2 (tape label reuse): pyope's counts fail a chi-square fit to the closed-form model (p < 0.001), while the tape-separated variant, which differs from pyope only in the tape labels, fits it (p at least 0.001).
- Control: the faithful Figure 2 sampler fits uniform (p at least 0.001).
The outcomes are told apart per cell: H2 fails if both pyope arms fit the model (no reuse effect) or both fail (model wrong); H1 fails if any zero-set count of the pyope arms is above 0.
