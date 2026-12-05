# Exposure ledger

Everything looked at before the seal. All of it used development keys sha256("dev|i") or the test namespace; none used the evaluation keys sha256("eval|i").

| Date | What was looked at | Keys | Cell (M, N) | What it showed | Effect on the design |
|---|---|---|---|---|---|
| 2026-12-01 | Exact ideal-coin model of pyope (no keys, closed form) | none | (3,6), (4,8), (5,10), (3,8), (4,16) | total variation from uniform 0.171 to 0.339; 1, 12, 21, 12 and 617 functions have probability 0 | chose the zero-probability set as the mechanism check; dropped total variation as an endpoint because its null value at 252 functions and 2000 keys is near 0.14 |
| 2026-12-01 | Baseline run, faithful and pyope | dev 0..1999 | (3,6) | faithful fits uniform (p = 0.664); pyope gives (4,5,6) 0 times | baseline accepted |
| 2026-12-01 | pyope counts against the ideal-coin model | dev 0..1999 | (3,6) | chi-square p = 1.7e-8: pyope departs from the model beyond the two coded differences | added the coin-reuse hypothesis |
| 2026-12-01 | pyope with leaf and inner tapes given distinct labels, against the ideal-coin model | dev 0..1999 | (3,6) | p = 0.383; (4,5,6) still 0 times | added the pyope_sep arm; raised keys to 20000 per cell after the power calculation in PROTOCOL.md |
| 2026-12-01 | Unit tests | test 0..49 | (3,6), (4,8), (5,10) | order preservation and round trips only, no distributions | none |
