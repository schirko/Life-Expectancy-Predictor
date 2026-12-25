# Enhancements and Bugs — Life Expectancy Predictor

The one task list for this project, started 2026-12-22. The earlier open items lived in the "Still
open" note at the end of DOCUMENTATION.md's build log, and they are carried over here (E1, E7).
Numbers are never reused or renumbered.

**Priority:**
- **High:** fix before the next push.
- **Medium:** fix soon. It matters to the project's honesty, legality or security.
- **Low:** worth doing when there's time.

Items that wait on the owner start with "Owner:". Feedback on the IntelliDec standard or checklist
starts with "Desk:".

## Open

| # | Type | Description | Priority |
|---|---|---|---|
| E1 | Bug | Small fallback-median leak. For a country with no data at all for an input, the fill-in value comes from medians computed on all rows, not just the training rows. The effect is expected to be tiny; measure it, then fix it the way FoldWinsorizer fixed clipping. | Low |
| E2 | Security | S11: move the presentation web viewer's inline script into its own file for the web copy, so every page works under a strict Content Security Policy. Keep the downloadable single-file version working offline. | Low |
| E3 | Security | Owner: S46, confirm Dependabot alerts are on for `schirko/Life-Expectancy-Predictor` (GitHub → Settings → Code security). Claude cannot see repository settings from here. | Medium |
| E4 | Security | S21: run `pip-audit -r requirements-lock.txt` monthly. When the image library releases a fixed version, raise it in `requirements-lock.txt`, run the tests, and record it in the change log. | Low |
| E6 | Enhancement | Owner: decide whether to purge the EM-DAT files from older git history. They were removed from the current tree in milestone 26, but EM-DAT's terms forbid redistribution and the repository is public. Purging rewrites history, so it needs the owner's OK. | Medium |
| E7 | Enhancement | Sub-national data: the one remaining idea for accuracy (noted in FINDINGS, not planned). | Low |
| E14 | Enhancement | Technical design BR-4: add a test that rows with no life-expectancy value are dropped by `load_and_clean`. | Low |
| E15 | Enhancement | Technical design BR-10: add tests for the uncertainty band. The raw band is the trees' 10th–90th percentile; `needed_factor` returns the smallest stretch reaching the target coverage; cross-fitted per-group coverage stays near 80%. | Medium |
| E16 | Enhancement | Technical design BR-11: add a test that the six mislabelled countries are counted as Developed in the fairness and band checks. | Low |
| E17 | Enhancement | Save the whole pipeline (clipping + forest) as the model file, or a second file next to it, so a loaded model can't be given unclipped inputs by mistake. Update DISASTER_RECOVERY.md expected files. | Low |

## Closed

| # | Type | Description | Priority | Closed |
|---|---|---|---|---|
| E12 | Security | S24: the pages loaded Google Fonts and, on each notebook page, two scripts from a CDN without integrity checks. Fonts are now self-hosted and the notebook export's scripts are removed; a test keeps it so. | High | 2026-12-22 |
| E13 | Enhancement | Docs standard rule 13: the owner's name replaced with "the owner" in every document, the README, code comments, `.env.example` and the lock file header. | Medium | 2026-12-22 |
| E5 | Enhancement | Owner: the project page footer and the presentation's cover and page footer show the owner's name; decide whether that is allowed. Answered by instructions v15 (2026-12-23): pages on the employer portfolio, schirko.com/scott, may name the owner, so the name stays. | Medium | 2026-12-23 |
| E10 | Enhancement | Desk: docs standard rule 13, say whether the name exception covers schirko.com/scott. Answered by instructions v15, which names schirko.com/scott as the employer portfolio. | Low | 2026-12-23 |
| E8 | Enhancement | Desk: security checklist S21. Say what to record when `pip-audit` reports an advisory that has no fixed version and is in a function the project never calls. Suggest: "Done, with the reason recorded, plus a monthly re-check task". Without this, projects may mark it Partly or leave it unrecorded. Adopted by the Desk in checklist version 3 (letter of 2026-12-23). | Low | 2026-12-24 |
| E9 | Enhancement | Desk: security checklist S50 and the AI tag. For a project that trains only a classical model from pinned libraries (scikit-learn), S50 is fully met by S21's lock file and scan. Say so in one line, so such projects don't hunt for model files to pin. Adopted by the Desk in checklist version 3 (letter of 2026-12-23). | Low | 2026-12-24 |
| E11 | Enhancement | Desk: security checklist, the "Hosted by" line. Name where the hosted project lists "what its pages add" for the host's processor list (S40). The template has no slot for it; this project put it under Privacy and legal. Adopted by the Desk in checklist version 3 (letter of 2026-12-23). | Low | 2026-12-24 |
