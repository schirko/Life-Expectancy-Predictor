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
| E26 | Enhancement | Docs standard 12, section 3.14: each notebook's first cell prints the computer name, Python version and date it ran. Needs the notebooks re-run on the owner's PC in PyCharm. | Low |
| E27 | Enhancement | Coding baseline: 17 Ruff findings in old code at adoption (2026-12-28); the 4 in `train_model.py` were fixed the same day because the commit hook checks every staged file whole. 13 left: 6 `zip()` without `strict=`, 2 loop variables used in a nested function (`data_prep.py`), 2 hand-built lists, 1 unused variable, 1 broad `except` in the deck-title check, 1 `dict()` call. Fix each when its file is next touched; `python -m ruff check .` lists them. | Low |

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
| E25 | Enhancement | CR-2026-12-25-8 (code review, medium): commit the BR-16 work and correct Technical-Design.md's "Matches code at" line. Committed as `4bb269c` by the owner; the line now names it. | Medium | 2026-12-25 |
| E18 | Enhancement | CR-2026-12-25-1 (code review, medium): let the page build write only to its own folder. Also refuse any SITE_DIR whose last folder isn't `life-expectancy` (except the default `site/` inside the project), with a test that tries another project's folder name. Fixed: `check_site_dir` also refuses any folder not named `life-expectancy` (except the project's own `site/`); test `test_refuses_another_projects_folder`. | Medium | 2026-12-27 |
| E19 | Enhancement | CR-2026-12-25-2 (code review, low): remove the duplicate reads of `deck.json` and `BLOB_MAP.json` and the inner `datauri` in `site_build/export_deck.py:build_pages`. Fixed: the duplicate reads and the inner `datauri` removed; `test_deck_source_builds_every_slide` still passes. | Low | 2026-12-27 |
| E20 | Bug | CR-2026-12-25-3 (code review, low): a config file with a YAML syntax error or a non-mapping top level should raise ConfigError naming the file, as BR-5 promises. Fixed: YAML errors and a non-mapping top level raise ConfigError naming the file; two tests in `test_config.py`. | Low | 2026-12-27 |
| E21 | Enhancement | CR-2026-12-25-4 (code review, low): in `analysis/outside_data_check.py`, replace the assert with an error that lists the first few country-years missing outside data. Fixed: `check_outside_coverage` lists the first ten missing country-years and raises SystemExit (no assert); tests in `test_outside_data.py`. | Low | 2026-12-27 |
| E22 | Enhancement | CR-2026-12-25-5 (code review, low): make `test_test_rows_do_not_move_the_limits` prove its name: fit the pipeline on a training split and check its clip limits equal training-only limits and differ from all-row limits. Fixed: the test now fits the real pipeline on a country-grouped training split and checks its limits equal training-only limits and differ from all-row limits; the old repeatability check kept as its own test. | Low | 2026-12-27 |
| E23 | Enhancement | CR-2026-12-25-6 (code review, low): tighten the "no outside resources" test to catch `//` addresses, CSS `url()`/`@import`, and hosts that only start with an allowed name. Fixed: `outside_resources()` checks every resource tag, `//` addresses and CSS `url()`/`@import`, matching hosts exactly, on every page including the deck viewer; `test_outside_resource_check_catches_every_form` proves the checker. | Low | 2026-12-27 |
| E24 | Bug | CR-2026-12-25-7 (code review, medium): the Somalia caption says three missing inputs, the results say four. Fix it and fill the remaining hand-typed numbers (test count, 586 held-out rows, 181 of 183, 606 zeros, 121 conflict years) from the saved results. Fixed: the caption now reads four (from the saved results); test count, held-out rows, zeros, conflict years and the 2015 zeros come from `site_build/page_facts.py`; the deck's numbers and the README and documentation test counts are pinned by tests. | Medium | 2026-12-27 |
