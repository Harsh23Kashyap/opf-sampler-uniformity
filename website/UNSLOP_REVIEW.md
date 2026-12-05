# Unslop review

Method: references/signs.md from Unslop by Damir Sokolovsky (CC BY 4.0, commit 620163e), checked against the QA screenshots of the first run: desktop-home.png and phone-text-250.png, 2 of the 3 allowed. tablet-text-200.png was not opened as an image; its overflow and squeeze checks passed in QA.

## Audit level

Light slop. The page was built from UI-SPEC.md with one paper ramp and one umber accent, so the passes were polish only.

## Signs checked and result

- Surfaces and color: no gradients, glows, blobs or glass. One accent, used on the action button, the ladder lines, pyope marks and the selected setting. Not found.
- Type: headings at weight 400 and 600, no uppercase tracked labels, no italic emphasis. Found: Hoefler Text set old-style figures in headings and disclosure titles next to lining mono figures in the summary. Fixed with `font-variant-numeric: lining-nums` on headings and summaries.
- Icons: none used. Not found.
- Spacing: 4px steps throughout. Found: in the chart legend the last swatch wrapped away from its label. Fixed by keeping each swatch and label together.
- Copy: no greetings, exclamation marks or hype. Found: the visible "Saved results loaded" line under the hero read as leftover chrome. It is now set small in the muted ink. A visually hidden version was tried first and failed the QA squeeze check at 200% and 250% text, so it was dropped.
- Components: one chart with two series, muted grid and mono labels. No pills or badges. Not found.
- Landing and hero: asymmetric split, one primary action, the hero visual is the research object (the code-group ladder). Not found.
- Motion: only the user-started three-step playback. Not found.
- Template look: the paper ramp and umber ink come from the one-part codebook direction, not a default grey. Not found.

## Layout fix from QA

At phone width with 250% text the function select and its label pushed the page to 508px wide against a 390px viewport. The select field now shrinks to its row and the select takes the full width.

## Rerun

QA was rerun after these fixes and once more after the status line change; the result is in qa/qa-report.json, and the first report is in qa/history/.
