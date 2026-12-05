# website

Static Vite site for this study. `npm run data` projects counts from results/extension/ into public/data.json (needs environment/.venv), `npm run build` writes dist/, `npm run check` compares every count, p-value and the data hash back to the results, and `npm run preview` serves dist/ on 127.0.0.1. `tools/check_export.py <file>` checks an exported evidence file against dist/data.json. Design notes are in UI-SPEC.md and UNSLOP_REVIEW.md. Set `SITE_BASE` before building for a subpath host.
