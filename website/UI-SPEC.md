# UI spec: one-part codebook

## Audience and job

A cryptographer, or a professor's student, who wants to know in two minutes what Order-Preserving Symmetric Encryption (Boldyreva, Chenette, Lee and O'Neill, EUROCRYPT 2009) set out to do, whether its uniformity theorem held when we ran Figure 2 as written, and what we found when we ran the same test on pyope 0.2.2. Their job on the page: pick one tiny setting, pick one real order-preserving function, read how many of 20000 keys each implementation sent to it, compare that with what uniform and our closed-form model predict, and export that evidence.

## Direction

- Product: a study page that shows a paper's sampler next to one library's code, function by function.
- Character: exact, ledger-like, a little old.
- World: the one-part codebook. Before computers, a one-part code listed plaintext words in alphabetical order next to code groups in numerical order, so the code kept order. An order-preserving function is that codebook page: plaintexts 1 to M on the left, code groups 1 to N on the right, joined by ruled lines that never cross.
- Moment: the code-group ladder for the selected function, plus the one count chart.
- Signature: ruled leader lines from a plaintext to its code group, used in the hero ladder and in the inspector ladder, nowhere else.

## Type pairing

Hoefler Text for headings and key figures, Charter for body text, Courier New for code groups, tuples and counts (tabular figures). All are macOS system faces, so nothing downloads; fallbacks are Georgia, serif and ui-monospace. Weights 400 and 600 only. Sizes: 1rem body, 1.25rem section headings, 2rem page title, 0.875rem captions.

## Palette with contrast

One warm paper ramp and one umber ink accent, light and dark. Every text and line pair is declared in palette.json and checked by `prt contrast`.

- Light: paper #f6f1e4, raised #fffaf0, ink #1f1a14, muted ink #5a4f42, rule #8c7b66, accent umber #532903.
- Dark: paper #17130e, raised #211b14, ink #efe6d6, muted ink #c2b5a0, rule #8a7a64, accent #e0a56a.
- Arm colours in the chart: faithful in ink, pyope in accent, tape-separated variant in muted ink with a dashed outline. The zero set is a hatched band, not a colour.

## Spacing

4px grid. Page edge 24px on phones and 32px on desktop, sections 48px apart, 16px inside groups. Line length capped at 68ch.

## Layout archetype

Codebook page split. First screen: on the left, the question, what the paper showed, the control result with its denominator, and one action (open the inspector); on the right, a static code-group ladder for the one function pyope never produced at (3, 6). Below, disclosures in this order: the paper, our study, the application, methods and limits, evidence, sources and licenses. Each claim sits under a heading that names its own setting.

## Signature visualisation

The code-group ladder: an SVG with M plaintext rows and N code-group rows, ruled lines from each plaintext to its code group. In the inspector it redraws for the selected function.

## Measured chart

One chart only: for the selected setting, a strip of every order-preserving function in lexicographic order, with the count of 20000 keys from the faithful arm and from pyope as two marks, a horizontal line at the uniform expectation, and the zero set hatched. Clicking a column selects that function; a select element does the same for keyboard users. Wide settings scroll inside a labelled region.

## Control states

Setting buttons with aria-pressed; a function select; a Compare toggle that pins the current function so a second one can be read against it; an Export button; a Play button that steps through the three settings once. Loading shows aria-busy text, failure shows an explained error and Retry. Focus ring 3px in the ink colour. Controls at least 44px.

## Motion

Only the user-started playback: three steps, 1.2 s apart, then it stops. It pauses when the tab is hidden. Under reduced motion the Play button is hidden and all three settings stay reachable through the buttons.

## Copy tone

Plain, specific sentences with denominators. Paper results and our results are never mixed in one sentence. No exclamation marks, no hype.

## References used

1. One-part codebooks as described in David Kahn, The Codebreakers (1967): informed the world and the ladder.
2. Figure 2 of ePrint 2012/624: informed the ladder rows and the setting names (M, N).
3. Unslop by Damir Sokolovsky (CC BY 4.0, commit 620163e), references/signs.md: informed the audit, one accent, hairline rules, sentence-case labels.
4. Printed statistical tables (ruled ledgers with tabular figures): informed the counts table and mono figures.
