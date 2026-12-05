# Substance

## What an expert learns

pyope 0.2.2, a public implementation of the Figure 2 scheme, does not sample a uniform order-preserving function even at N of 10 or less: its HG zero branch makes 1 of 20, 12 of 70 and 21 of 252 functions impossible, and its coin reuse between a plaintext and an equal midpoint accounts for the rest of the misfit (pyope p below 1e-300 at 2 of 3 cells, the tape-separated variant p = 0.285 to 0.851), while Figure 2 as written fits uniform at 3 of 3 cells.

## Strongest objection

The cells are tiny (N at most 10) and pyope's defaults map 2^15 plaintexts into 2^31 ciphertexts, so the size of these biases at practical parameters is unmeasured. The closed-form model also assumes an exact HG sampler, so a fit at these cells says nothing about pyope's floating-point HG accuracy at large N, and novelty was not searched.

## Auditor verdict


Accept. Every one of the 10 claims traces to a JSON field in results/extension/ or results/extension-validation.json that holds the stated value; the validator passed 87 of 87 checks and rejected 6 of 6 planted corruptions, and the clean rerun matched every count. The finding is narrow but real: a measured departure in pyope 0.2.2's code with the paper's Figure 2 as a passing control, and the tiny cells and the unsearched novelty are stated as limits rather than hidden.
