# Claims

Every sentence and number that may appear on the site or in the email. Paper: Order-Preserving Symmetric Encryption (EUROCRYPT 2009; ePrint 2012/624). Implementation tested: pyope 0.2.2. Machine-readable copy with display values: claims.json.

## C1 (clean rerun)

pyope 0.2.2 put 0 of 20000 keys on the zero set its HG zero branch predicts, and so did the tape-separated variant, at each of the cells (M, N) = (3, 6), (4, 8) and (5, 10).

Evidence: `results/extension/cell-M3-N6.json#/arms/pyope/zero_set_count`, `results/extension/cell-M4-N8.json#/arms/pyope/zero_set_count`, `results/extension/cell-M5-N10.json#/arms/pyope/zero_set_count`, `results/extension/cell-M5-N10.json#/arms/pyope_sep/zero_set_count`, `results/rerun.json#/matched`

## C2 (separately implemented local validation)

The zero set holds 1 of 20, 12 of 70 and 21 of 252 order-preserving functions at the three cells.

Evidence: `results/extension/cell-M3-N6.json#/zero_set_size`, `results/extension/cell-M4-N8.json#/zero_set_size`, `results/extension/cell-M5-N10.json#/zero_set_size`, `results/extension-validation.json#/passed`

## C3 (clean rerun)

Against a closed-form model of pyope's HG zero branch and leaf halving, pyope gives chi-square p = 3.5e-220 at (3, 6) and below 1e-300 at (4, 8) and (5, 10).

Evidence: `results/extension/cell-M3-N6.json#/arms/pyope/gof_vs_ideal_model_p`, `results/extension/cell-M4-N8.json#/arms/pyope/gof_vs_ideal_model_p`, `results/extension/cell-M5-N10.json#/arms/pyope/gof_vs_ideal_model_p`, `results/rerun.json#/matched`

## C4 (clean rerun)

With leaf and inner coin tapes labelled apart and nothing else changed, the same test gives p = 0.851, 0.850 and 0.285.

Evidence: `results/extension/cell-M3-N6.json#/arms/pyope_sep/gof_vs_ideal_model_p`, `results/extension/cell-M4-N8.json#/arms/pyope_sep/gof_vs_ideal_model_p`, `results/extension/cell-M5-N10.json#/arms/pyope_sep/gof_vs_ideal_model_p`, `results/rerun.json#/matched`

## C5 (separately implemented local validation)

All sealed primary targets were met at 3 of 3 cells, so both hypotheses are supported at these three tiny cells only.

Evidence: `results/extension-validation.json#/recomputed/primary_endpoint`

## C6 (clean rerun)

The control, Figure 2 implemented as written with the same keys and coin source, fits a uniform distribution with p = 0.960, 0.930 and 0.386.

Evidence: `results/extension/cell-M3-N6.json#/arms/faithful/gof_vs_uniform_p`, `results/extension/cell-M4-N8.json#/arms/faithful/gof_vs_uniform_p`, `results/extension/cell-M5-N10.json#/arms/faithful/gof_vs_uniform_p`, `results/rerun.json#/matched`

## C7 (separately implemented local validation)

The control put 1005, 3450 and 1703 of 20000 keys on the zero set, against uniform masses of 0.05, 0.171 and 0.083, within 4 standard errors at 3 of 3 cells.

Evidence: `results/extension/cell-M3-N6.json#/arms/faithful/zero_set_count`, `results/extension/cell-M4-N8.json#/arms/faithful/zero_set_count`, `results/extension/cell-M5-N10.json#/arms/faithful/zero_set_count`, `results/extension-validation.json#/passed`

## C8 (clean rerun)

The control's maximum recursion depth was 4, 4 and 5, equal to ceil(log2 N) + 1 at 3 of 3 cells; the validator did not recompute depth.

Evidence: `results/extension/cell-M3-N6.json#/faithful_depth_max`, `results/extension/cell-M4-N8.json#/faithful_depth_max`, `results/extension/cell-M5-N10.json#/faithful_depth_max`, `results/extension-validation.json#/not_recomputed`

## C9 (separately implemented local validation)

An independent validator passed 87 of 87 checks and rejected 6 of 6 planted corruptions; a clean rerun matched every count exactly.

Evidence: `results/extension-validation.json#/checks`, `results/extension-validation.json#/corruption_tests`, `results/rerun.json#/matched`

## C10 (unrun)

Not run: the Theorem 3.1 big-jump adversary against pyope, pyope's floating-point HG accuracy at larger N, and a search for prior reports of these differences.

Evidence: `PROTOCOL.md`

