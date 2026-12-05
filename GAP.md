# Gap

## Demonstrated

The paper proves, and does not measure. Theorem 4.2 (PDF page 14): with truly random coins, LazySample (Figure 1) samples a uniformly random order-preserving function from D to R, against any unbounded adversary. Proposition 4.3 (PDF page 15): at most log N + 1 recursive calls. Theorem 5.3: the scheme OPE_HG (Figure 2) is POPF-CCA secure up to the PRF advantage of TapeGen plus a floating-point term lambda. Assumptions: TapeGen is a PRF evaluated on (D, R, 0||y) for inner nodes and (D, R, 1||m) at leaves, and HG is sampled exactly. Theorem 3.1 (PDF page 9) gives an IND-OCPA attack with advantage above 1/(2t) when N < t^floor(M/4). No data sets; no experiments.

## Reproducible here

- Theorem 4.2 on tiny domains, by enumerating every order-preserving function (C(N, M) of them) and comparing sampled frequencies with 1/C(N, M). Done on the development slice M = 3, N = 6 with 2000 keys: chi-square p = 0.664 for our Figure 2 implementation (BASELINE_FIDELITY.md).
- Proposition 4.3 as a recursion count: maximum 4 calls over 6000 encryptions at N = 6.
- The same check on pyope 0.2.2, a public MIT implementation of this scheme. Each encryption takes well under a millisecond, so 20000 keys per cell run in under two minutes.
- Not attempted at quick depth: Theorem 3.1 attack advantage, and section 6 (NHG).

## Weakness

The guarantee covers the algorithm in Figure 2, not code that claims to implement it. pyope 0.2.2 departs from Figure 2 in three places read in `pyope/ope.py` and `pyope/stat.py`:
1. When the HG draw is 0, `sample_hgd` returns `in_range.start`, which sends one plaintext left. Figure 2 sets x = d and sends none. Functions whose image misses the left half of the range can then never appear.
2. The leaf draw halves the window at a floor midpoint with one coin per split, so a window of 3 gives 1/4, 1/4, 1/2.
3. `tape_gen` is keyed on one integer (the midpoint, or the plaintext at a leaf) with no (D, R, bit) label, so a plaintext m and a midpoint m read the same coins.
On the development slice, pyope never produced (4, 5, 6) in 2000 keys, and its frequencies departed from a closed-form model of differences 1 and 2 (p = 1.7e-8). With difference 3 removed, they matched that model (p = 0.383). These are development observations, not the sealed result.

## Prior work

The paper itself states the leakage of a random OPF is out of scope and that it does not recommend practical use (section 1). The extracted text of the ePrint version has no citation to a later leakage analysis, so no later work was met in the reading. A follow-up by an overlapping author set (CRYPTO 2011) is listed in SELECTION.md from memory only and was not read. We did not search for audits of pyope; whether its distribution differences are already reported is unknown (quick depth, not searched).

## Outcomes

- Useful: on fresh evaluation keys, pyope gives zero mass on the predicted zero set, fails to fit the closed-form model, and the tape-separated variant fits it, at each of the three cells. That splits pyope's non-uniformity into named causes.
- Tie: pyope and the tape-separated variant both fit the model at a cell, so coin reuse has no detectable effect there.
- Failure: the faithful control fails uniformity, or pyope puts mass on the zero set; either means our model or our control is wrong.
