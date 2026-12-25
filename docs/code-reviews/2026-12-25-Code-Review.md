# Code Review: Life-Expectancy-Predictor

<!-- Written by `python -m llm_lab audit` on 2026-12-25T11:43:23 (header and file lists) and completed by Claude
the same day after checking all 399 findings against the code at the commit below (grades in review.csv).
Follows the code review agreement, version 1. To be delivered to the project by IntelliDec Desk after the
owner approves; the project's copy becomes the master. -->

## Header

| | |
|---|---|
| Project | Life-Expectancy-Predictor |
| Commit reviewed | `2617fa073352aadc219f258d6a571b07a330bfe5` |
| Date | 2026-12-25 |
| Models | `qwen2.5-coder:14b` (9ec8897f747e), `deepseek-coder-v2:16b` (63fb193b3a9b), `qwen3-coder:30b` (06c1097efce0) |
| Prompt version | 1 |
| Reviewed by | Local models (first pass), then Claude, who checked every finding against the code |
| Files covered | 41 files, 3,977 lines, all the project's code except the notebooks (listed below) |
| Files skipped, and why | Listed below. Not covered either: the uncommitted changes in the working folder (see CR-2026-12-25-8) |

**Files covered**

- `analysis/external_data.py` (165 lines)
- `analysis/fairness_check.py` (174 lines)
- `analysis/interval_calibration.py` (127 lines)
- `analysis/leak_check.py` (95 lines)
- `analysis/outside_data_check.py` (177 lines)
- `analysis/shrinkage_check.py` (143 lines)
- `config_loader.py` (167 lines)
- `data_prep.py` (191 lines)
- `presentation/deck_source/deck.css` (45 lines)
- `presentation/deck_source/slides/band.html` (13 lines)
- `presentation/deck_source/slides/cover.html` (10 lines)
- `presentation/deck_source/slides/data.html` (12 lines)
- `presentation/deck_source/slides/didnt-help.html` (14 lines)
- `presentation/deck_source/slides/drivers.html` (13 lines)
- `presentation/deck_source/slides/fairness.html` (12 lines)
- `presentation/deck_source/slides/hardest.html` (15 lines)
- `presentation/deck_source/slides/hidden.html` (14 lines)
- `presentation/deck_source/slides/hiv.html` (13 lines)
- `presentation/deck_source/slides/honest.html` (17 lines)
- `presentation/deck_source/slides/how.html` (20 lines)
- `presentation/deck_source/slides/lesson.html` (13 lines)
- `presentation/deck_source/slides/next.html` (12 lines)
- `presentation/deck_source/slides/question.html` (12 lines)
- `presentation/deck_source/slides/shrinkage.html` (14 lines)
- `presentation/deck_source/slides/two-scores.html` (14 lines)
- `presentation/deck_source/slides/verdict.html` (17 lines)
- `site_build/build_site.py` (596 lines)
- `site_build/export_deck.py` (158 lines)
- `site_build/presentation_charts.py` (242 lines)
- `site_build/site_template.html` (253 lines)
- `tests/conftest.py` (38 lines)
- `tests/test_cleaning.py` (38 lines)
- `tests/test_config.py` (17 lines)
- `tests/test_disaster_recovery.py` (49 lines)
- `tests/test_evaluation.py` (23 lines)
- `tests/test_leak_free_clipping.py` (38 lines)
- `tests/test_notebooks.py` (32 lines)
- `tests/test_results_and_docs.py` (87 lines)
- `tests/test_site_build.py` (109 lines)
- `train_model.py` (575 lines)
- `tune_hyperparameters.py` (203 lines)

**Files skipped**

- data, generated or installed files: 3 files
- empty file: 1 file
- not a code file: 61 files
- notebook (left out by the owner's choice): 9 files
- over 200 KB (likely generated or exported): 1 file

## Summary

**Overall: healthy.** This is careful, well-tested code. Its central promise, an honest test on countries the model has never seen, is built into the pipeline and checked by tests. The review found **no critical issue**. Eight items are worth doing:

- **Six from the models.** The most important is a stronger guard on where the page build may write (CR-2026-12-25-1, medium).
- **Two that Claude noticed while checking.** The project page states one fact that contradicts the saved results (Somalia, CR-2026-12-25-7). And the business rule added last night (BR-16) is still uncommitted, so it wasn't reviewed (CR-2026-12-25-8).

The three local models raised 399 findings in all. Claude checked each one against the code:

- **13 worth doing.** They describe 6 distinct items, because several models often raised the same thing.
- **228 already fine.** Technically true but not worth changing, mostly "slow" on a few thousand rows.
- **158 wrong.** The model misread the code.

| Category (as the model labelled it) | Worth doing | Already fine | Wrong |
|---|---|---|---|
| Correctness | 5 | 39 | 40 |
| Security | 3 | 11 | 22 |
| Performance | 1 | 76 | 45 |
| Error handling | 2 | 43 | 22 |
| Style and readability | 2 | 55 | 24 |
| Design | 0 | 1 | 2 |
| Tests | 0 | 0 | 0 |
| Documentation | 0 | 1 | 0 |
| Dependencies and configuration | 0 | 2 | 3 |
| **Total** | **13** | **228** | **158** |

## Positive observations

Written by Claude from the code, not by the models.

- **The leak fix is built in, not bolted on.** Outlier clipping is the first step of the model pipeline (`train_model.py:rf_pipeline`). So every cross-validation fold learns its limits from its own training rows. A test proves the result matches scipy's definition exactly (`data_prep.py:FoldWinsorizer`, `tests/test_leak_free_clipping.py`).
- **Every comparison is paired and honest.** The analysis scripts reuse the same country-held-out folds for each variant. Corrections and the uncertainty band are fitted on other folds' countries (cross-fitting and nested folds in `analysis/interval_calibration.py` and `analysis/shrinkage_check.py`), so no country helps judge itself.
- **It fails fast with a clear message.** The config is checked against the CSV's real headers before any work starts, and every problem is listed in plain words (`config_loader.py:validate_schema`, `train_model.py:main`).
- **Documents are tied to results by tests.** The headline numbers in the README, findings and documentation are checked against the saved results on every test run (`tests/test_results_and_docs.py`). The recovery document's checksums and coverage are tested too (`tests/test_disaster_recovery.py`).
- **The public page is guarded.**
  - The build refuses to write the portfolio root.
  - It removes third-party scripts from notebook pages and links to unpublished documents on GitHub.
  - It checks that every page carries the back bar and noindex (`site_build/build_site.py`).
  - Data whose licence forbids sharing stays out of git, and a test enforces it (BR-13).
- **Honest about its own null results.** The outside-data experiment that didn't help is kept, explained and tested as a null result (`tests/test_results_and_docs.py:test_outside_data_check_is_a_null_result_as_documented`).

## Checklist

| Check | Answer | Note |
|---|---|---|
| Style is consistent (naming, layout) | Yes | Small duplicate block in `export_deck.py` (CR-2026-12-25-2) |
| Tests cover the main behaviour | Mostly | Three business rules still have no direct test: BR-4, BR-10, BR-11 (the project's own E14-E16). Two existing tests could prove more (CR-2026-12-25-5, -6) |
| No obvious security issues | Yes | No secrets in the code; `.env` is git-ignored; no outside scripts on the page. The write guard could be tighter (CR-2026-12-25-1) |
| Errors are handled, not silently ignored | Yes | One config error and one assertion could say more (CR-2026-12-25-3, -4) |
| Documentation matches the code | Partly | One page caption contradicts the results, and the design document's commit line is out of date (CR-2026-12-25-7, -8) |
| Dependencies are pinned and current | Not reviewed | `requirements.txt` was outside this review's scope; the project tracks one open advisory as its E4 |

## Worth doing

For the owner to approve. Nothing here becomes a task until the owner says so and the Desk delivers it.

**Priority:** high (wrong results, a security hole, data loss, or anything critical), medium (should fix), low (optional). **Effort:** small (under an hour), medium (part of a day), large (more).

### CR-2026-12-25-1: let the page build write only to its own folder

| | |
|---|---|
| Location | `site_build/build_site.py:65` (the SITE_DIR guard) |
| Category | Design |
| Related | BR-14; the 2026-11-16 ownership rule |
| Priority | Medium |
| Effort | Small |
| Found by | deepseek-coder-v2 (1 finding: F250) |

**What's wrong and why it matters:** the guard stops one wrong setting, SITE_DIR pointing at the portfolio root. Any other folder is allowed. A one-word typo in `.env` pointing at another project's folder, for example the meat-prices page, would let this build overwrite that project's published pages. BR-14 and the ownership rule say this project writes only to its own folder.

**Suggested fix:** also refuse any SITE_DIR whose last folder isn't `life-expectancy`, except the default `site/` folder inside the project. Add a test beside `test_refuses_to_write_the_portfolio_root` that tries another project's folder name.

### CR-2026-12-25-7: the page's Somalia caption contradicts the results

| | |
|---|---|
| Location | `site_build/site_template.html:191` |
| Category | Documentation |
| Related | BR-12 (numbers come from the saved results) |
| Priority | Medium |
| Effort | Small |
| Found by | Claude while checking (not a model finding; not counted in the model measurements) |

**What's wrong and why it matters:** the caption under the hardest-countries chart says Somalia "has no data for three inputs". The saved results (`model/diagnostics.json`, hard cases) and the slide deck both say **four**. It is the one checkable fact on the public page that is wrong. A few other numbers are also typed by hand rather than filled in from the results. They are correct today but will drift on the next retrain or test addition:

- "46 automated tests": the page (line 227) and the deck's "how" slide
- "586 held-out rows": a chart title (`build_site.py:238`)
- "181 of 183" and "of 183": a chart (`presentation_charts.py:91-92`)
- "606" zeros and "121" conflict years: the page (lines 173, 159)

**Suggested fix:** correct the caption to four. Fill these numbers from the saved results the way the rest of the page is filled, so BR-12's promise also covers the page and charts.

### CR-2026-12-25-3: a broken config file should give the clear error BR-5 promises

| | |
|---|---|
| Location | `config_loader.py:66-70` (`load_config`) |
| Category | Error handling |
| Related | BR-5 |
| Priority | Low |
| Effort | Small |
| Found by | deepseek-coder-v2 (1 finding: F226) |

**What's wrong and why it matters:** an empty config file gets a clear message. But a file with a YAML syntax error surfaces as a raw YAML parser error, and a file whose top level isn't a list of settings fails with a confusing TypeError. Neither gives the plain ConfigError the rest of the loader produces.

**Suggested fix:** catch YAML parse errors and a non-mapping top level, and raise ConfigError naming the file, as the other checks do.

### CR-2026-12-25-4: say which country-years are missing outside data

| | |
|---|---|
| Location | `analysis/outside_data_check.py:85` |
| Category | Error handling |
| Related | none |
| Priority | Low |
| Effort | Small |
| Found by | qwen2.5-coder (1 finding: F28) |

**What's wrong and why it matters:** if any country-year lacks outside data, the check stops with one generic sentence. That would happen after a new country-name mismatch, or if a country's volatility comes out blank. The failure gives no hint which rows are affected, and the check disappears entirely if Python runs with optimisation on.

**Suggested fix:** replace the assert with an error that lists the first few missing country-years.

### CR-2026-12-25-5: make the clipping test prove what its name says

| | |
|---|---|
| Location | `tests/test_leak_free_clipping.py:16-26` |
| Category | Tests |
| Related | BR-7 |
| Priority | Low |
| Effort | Small |
| Found by | qwen3-coder (1 finding: F359) |

**What's wrong and why it matters:** `test_test_rows_do_not_move_the_limits` fits the clipper twice on the same training rows. That shows the fit is repeatable, not that held-out rows can't shape the limits. BR-7 is the project's leak fix, so its main test should show the guarantee directly.

**Suggested fix:** fit the real pipeline on a training split. Check that its clip limits equal limits learned from the training rows alone, and differ from limits learned on all rows.

### CR-2026-12-25-6: tighten the "no outside resources" check

| | |
|---|---|
| Location | `tests/test_site_build.py:44` |
| Category | Tests |
| Related | BR-14; security checklist S24 |
| Priority | Low |
| Effort | Small |
| Found by | deepseek-coder-v2, qwen2.5-coder, qwen3-coder (3 findings: F188, F267, F378) |

**What's wrong and why it matters:** this test is the proof that no page loads a script, font or stylesheet from another site, but its pattern sees only `<script>`/`<link>` addresses that start with `http(s)://`. It would miss:

- an address starting `//`
- a font loaded from CSS `url()` or `@import`
- a host that merely starts with an allowed name, such as `github.com.example.net`

**Suggested fix:** also look for `//` addresses and CSS `url()`/`@import`, and match the allowed hosts exactly.

### CR-2026-12-25-2: remove the duplicate lines in the deck export

| | |
|---|---|
| Location | `site_build/export_deck.py:48-54` (`build_pages`) |
| Category | Style and readability |
| Related | none |
| Priority | Low |
| Effort | Small |
| Found by | deepseek-coder-v2, qwen2.5-coder, qwen3-coder (6 findings: F97, F98, F253, F331, F332, F333) |

**What's wrong and why it matters:** `deck.json` and `BLOB_MAP.json` are each read twice in a row (lines 48-51). `datauri` is defined a second time inside the function, although the same function exists at line 41. Nothing breaks, but a reader has to stop and check whether the copies differ. All three models found this.

**Suggested fix:** delete the repeated two lines and the inner `datauri`.

### CR-2026-12-25-8: commit BR-16 and correct the design document's commit line

| | |
|---|---|
| Location | `site_build/build_site.py`, `tests/test_site_build.py` (working folder); `docs/Technical-Design.md` header |
| Category | Documentation |
| Related | BR-16 |
| Priority | Medium |
| Effort | Small |
| Found by | Claude while checking (not a model finding) |

**What's wrong and why it matters:** Technical-Design.md says it "matches code at 2617fa0" and that "only documents have changed since". But BR-16's code (`read_milestones`, `milestone_line`) and its test aren't in that commit or any other. They exist only as uncommitted changes in the working folder (saved 2026-12-24, after the last commit). So this review, which covers 2617fa0 as the design document states, did not review BR-16's code. And until it is committed, the rule has no off-site copy.

**Suggested fix:** commit the BR-16 work, then update the design document's "Matches code at" line to that commit. BR-16's code can be included in the next review.

## Already fine

The model raised it, but the code is right, or the point isn't worth a change in a project of this size. One line each, by file.

| Model's point | Location | Why it's fine |
|---|---|---|
| F1 (qwen2.5-coder) sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__)))) | `analysis/external_data.py:48` | Redundant when run with 'python -m' from the project folder, as the docstring says, but harmless |
| F219 (deepseek-coder-v2) Using `str.split` and `iterrows` for string splitting and row iteration can be slow for... | `analysis/external_data.py:96` | UCDP has a few hundred conflict-years in range; nothing to gain |
| F274 (qwen3-coder) Unmatched UCDP names are only printed but not handled | `analysis/external_data.py:103` | Printing unmatched names for the owner to add to NAME_MAP is the documented process (docstring) |
| F5 (qwen2.5-coder) e['Country'].map(lambda n: NAME_MAP.get(n, n)) | `analysis/external_data.py:111` | A one-line lambda over a dictionary is clear |
| F275 (qwen3-coder) Unmatched EM-DAT names are only printed but not handled | `analysis/external_data.py:117` | Same: the printout is how NAME_MAP is maintained |
| F6 (qwen2.5-coder) ratios = (t.diff().std() / overall_sd).replace([np.inf, -np.inf], np.nan) | `analysis/external_data.py:133` | Deliberate: a column with no spread gives inf, which becomes NaN and is skipped by the median |
| F277 (qwen3-coder) Inefficient MultiIndex creation for large datasets | `analysis/external_data.py:143` | About 3,000 country-years; nothing to gain |
| F7 (qwen2.5-coder) grid = pd.MultiIndex.from_product([countries, list(YEARS)], names=['Country', 'Year']).... | `analysis/external_data.py:144` | About 3,000 country-years; nothing to gain |
| F8 (qwen2.5-coder) out = (grid.merge(conflict_table(countries), how='left', on=['Country', 'Year']) .merge... | `analysis/external_data.py:145` | About 3,000 country-years; nothing to gain |
| F9 (qwen2.5-coder) out = out.merge(reporting_quality(config), how='left', left_on='Country', right_index=T... | `analysis/external_data.py:150` | About 3,000 country-years; nothing to gain |
| F220 (deepseek-coder-v2) The calculation of band_mae in the reweighted MAE calculation is inefficient due to rep... | `analysis/fairness_check.py:101` | Six bands; nothing to gain |
| F280 (qwen3-coder) Hardcoded random seed for reproducibility | `analysis/fairness_check.py:115` | A fixed seed is deliberate, so the published numbers can be reproduced |
| F15 (qwen2.5-coder) No error handling for data loading | `analysis/fairness_check.py:140` | A local analysis script; pandas and the OS already give clear errors here |
| F16 (qwen2.5-coder) No error handling for data processing | `analysis/fairness_check.py:150` | A local analysis script; pandas and the OS already give clear errors here |
| F283 (qwen3-coder) Inefficient groupby operation for gap calculation | `analysis/fairness_check.py:153` | About 190 countries; nothing to gain |
| F17 (qwen2.5-coder) No error handling for file writing | `analysis/fairness_check.py:163` | A local analysis script; pandas and the OS already give clear errors here |
| F221 (deepseek-coder-v2) np.quantile can be slow for large arrays | `analysis/interval_calibration.py:43` | About 2,900 rows per call; nothing to gain |
| F288 (qwen3-coder) Potential file path manipulation vulnerability | `analysis/interval_calibration.py:118` | The output path is a fixed constant inside the project |
| F19 (qwen2.5-coder) Dropping rows with NaN values can lead to data loss. | `analysis/leak_check.py:45` | The same rows are dropped as in training; imputation leaves no gaps (BR-3) |
| F25 (qwen2.5-coder) Using `json.dump` with `indent=2` can be inefficient for large datasets. | `analysis/leak_check.py:87` | A tiny results file; indentation keeps it readable |
| F292 (qwen3-coder) No error handling for file write operation | `analysis/leak_check.py:87` | An OS error naming the file is clear enough for a local analysis script |
| F29 (qwen2.5-coder) Using a list comprehension to create `draws` can be inefficient for large datasets. | `analysis/outside_data_check.py:123` | 2,000 draws of about 190 numbers; under a second |
| F31 (qwen2.5-coder) Copying the entire array `xs` for each permutation can be inefficient. | `analysis/outside_data_check.py:146` | The copy is needed so the permutation doesn't change the real test data; the fold is small |
| F296 (qwen3-coder) No error handling for JSON write operation | `analysis/outside_data_check.py:165` | A local analysis script; an OS error naming the file is clear enough |
| F297 (qwen3-coder) Inconsistent formatting of output messages | `analysis/outside_data_check.py:170` | Console progress lines; consistency here adds little |
| F225 (deepseek-coder-v2) The `calibration_slope` function uses a LinearRegression model to fit the predicted val... | `analysis/shrinkage_check.py:56` | np.polyfit would be shorter, but fitting one line to 2,900 points costs nothing |
| F300 (qwen3-coder) Potential file path manipulation vulnerability | `analysis/shrinkage_check.py:131` | The output path is a fixed constant inside the project |
| F301 (qwen3-coder) Inconsistent formatting in print statement | `analysis/shrinkage_check.py:135` | It is all f-strings, joined across lines; that is normal Python |
| F33 (qwen2.5-coder) Using a list for `sort_columns` may not be the most efficient data structure. | `config_loader.py:43` | A tuple would change nothing in practice |
| F302 (qwen3-coder) Insecure file access pattern | `config_loader.py:63` | If the path is a folder, open() fails with its own clear error; not a security issue for a local config path |
| F305 (qwen3-coder) Inefficient set creation from list comprehension | `config_loader.py:134` | A set comprehension over a few dozen headers; nothing to gain |
| F38 (qwen2.5-coder) The warning filter is applied globally, which might suppress warnings from other parts... | `data_prep.py:24` | The filter matches one specific scipy message only, so nothing else is hidden |
| F39 (qwen2.5-coder) Creating a copy of the DataFrame in each function can be inefficient if the DataFrame i... | `data_prep.py:30` | The copy is deliberate, so callers' data is never changed; The dataset is about 2,900 rows and 20 columns, so this costs nothing measurable |
| F40 (qwen2.5-coder) The rename method is called with inplace=True, which can lead to unexpected behavior if... | `data_prep.py:31` | inplace=True acts on the function's own copy (line 29), so nothing outside is affected |
| F306 (qwen3-coder) In-place replacement of column values may not work as expected for all data types | `data_prep.py:39` | The configured zero-as-null columns are numeric (BR-1); a theoretical type problem only |
| F41 (qwen2.5-coder) Using apply with a lambda function can be slower than vectorized operations. | `data_prep.py:44` | A vectorised mask would be slightly tidier, but The dataset is about 2,900 rows and 20 columns, so this costs nothing measurable |
| F228 (deepseek-coder-v2) Lambda function in range_as_null could be confusing | `data_prep.py:44` | The lambda is short and its rule is documented as BR-2 |
| F307 (qwen3-coder) Lambda function in apply() may not handle all edge cases properly | `data_prep.py:44` | The configured range columns are numeric (BR-2); a theoretical edge case only |
| F42 (qwen2.5-coder) The interpolation is done in a loop, which can be inefficient for large DataFrames. | `data_prep.py:61` | The dataset is about 2,900 rows and 20 columns, so this costs nothing measurable |
| F229 (deepseek-coder-v2) Interpolation method could be improved | `data_prep.py:63` | Linear interpolation is the documented rule (BR-3); making it configurable isn't needed |
| F308 (qwen3-coder) Repeated groupby operations on the same column may be inefficient | `data_prep.py:63` | The dataset is about 2,900 rows and 20 columns, so this costs nothing measurable |
| F43 (qwen2.5-coder) The group median calculation is done in a loop, which can be inefficient for large Data... | `data_prep.py:67` | The dataset is about 2,900 rows and 20 columns, so this costs nothing measurable |
| F230 (deepseek-coder-v2) Fallback to group median could be inefficient | `data_prep.py:67` | The dataset is about 2,900 rows and 20 columns, so this costs nothing measurable |
| F44 (qwen2.5-coder) The winsorization is done in a loop, which can be inefficient for large DataFrames. | `data_prep.py:91` | The dataset is about 2,900 rows and 20 columns, so this costs nothing measurable |
| F45 (qwen2.5-coder) The fit method sorts the columns in each iteration, which can be inefficient for large... | `data_prep.py:134` | Sorting each column is how the cut-off values are found; it has to happen |
| F48 (qwen2.5-coder) The missingness report calculations are done in a loop, which can be inefficient for la... | `data_prep.py:182` | The dataset is about 2,900 rows and 20 columns, so this costs nothing measurable |
| F312 (qwen3-coder) Redundant conditional check in missingness_report | `data_prep.py:182` | True that the check is redundant, but it is harmless |
| F232 (deepseek-coder-v2) Using absolute positioning for the footer is not ideal for performance and can be probl... | `presentation/deck_source/deck.css:38` | The deck is a fixed 1920 x 1080 slide canvas kept in step with the Claude Slides artifact (export_deck.py); fixed sizes and per-slide inline layout are how that format works, and changing them would break the match |
| F233 (deepseek-coder-v2) The image src attribute contains a long, encoded string which could be optimized for be... | `presentation/deck_source/slides/band.html:5` | These /_blob/ addresses are the Slides artifact's image references; export_deck.py swaps each for the real chart via BLOB_MAP.json (lines 73-75) |
| F314 (qwen3-coder) Hardcoded image dimensions may cause layout shifts | `presentation/deck_source/slides/band.html:5` | The deck is a fixed 1920 x 1080 slide canvas kept in step with the Claude Slides artifact (export_deck.py); fixed sizes and per-slide inline layout are how that format works, and changing them would break the match |
| F315 (qwen3-coder) Image sizing approach may not be responsive | `presentation/deck_source/slides/band.html:5` | The deck is a fixed 1920 x 1080 slide canvas kept in step with the Claude Slides artifact (export_deck.py); fixed sizes and per-slide inline layout are how that format works, and changing them would break the match |
| F234 (deepseek-coder-v2) The image source URL is hardcoded and includes a long hexadecimal string | `presentation/deck_source/slides/cover.html:2` | These /_blob/ addresses are the Slides artifact's image references; export_deck.py swaps each for the real chart via BLOB_MAP.json (lines 73-75) |
| F49 (qwen2.5-coder) The image is hardcoded with a specific width and height. | `presentation/deck_source/slides/didnt-help.html:5` | The deck is a fixed 1920 x 1080 slide canvas kept in step with the Claude Slides artifact (export_deck.py); fixed sizes and per-slide inline layout are how that format works, and changing them would break the match |
| F236 (deepseek-coder-v2) Inline styles in HTML | `presentation/deck_source/slides/didnt-help.html:5` | The deck is a fixed 1920 x 1080 slide canvas kept in step with the Claude Slides artifact (export_deck.py); fixed sizes and per-slide inline layout are how that format works, and changing them would break the match |
| F237 (deepseek-coder-v2) The image source URL is hardcoded and lacks context | `presentation/deck_source/slides/drivers.html:5` | These /_blob/ addresses are the Slides artifact's image references; export_deck.py swaps each for the real chart via BLOB_MAP.json (lines 73-75) |
| F54 (qwen2.5-coder) Image source URL is hardcoded. | `presentation/deck_source/slides/hardest.html:5` | These /_blob/ addresses are the Slides artifact's image references; export_deck.py swaps each for the real chart via BLOB_MAP.json (lines 73-75) |
| F239 (deepseek-coder-v2) The image tag contains inline styles for width and height | `presentation/deck_source/slides/hardest.html:5` | The deck is a fixed 1920 x 1080 slide canvas kept in step with the Claude Slides artifact (export_deck.py); fixed sizes and per-slide inline layout are how that format works, and changing them would break the match |
| F55 (qwen2.5-coder) Inline styles are used. | `presentation/deck_source/slides/hardest.html:6` | The deck is a fixed 1920 x 1080 slide canvas kept in step with the Claude Slides artifact (export_deck.py); fixed sizes and per-slide inline layout are how that format works, and changing them would break the match |
| F56 (qwen2.5-coder) Long paragraph without proper line breaks. | `presentation/deck_source/slides/hardest.html:14` | Slide text and speaker notes, written to be read aloud; no structural problem |
| F240 (deepseek-coder-v2) Inline styles in the img tag | `presentation/deck_source/slides/hidden.html:5` | The deck is a fixed 1920 x 1080 slide canvas kept in step with the Claude Slides artifact (export_deck.py); fixed sizes and per-slide inline layout are how that format works, and changing them would break the match |
| F57 (qwen2.5-coder) Hardcoded image dimensions | `presentation/deck_source/slides/hiv.html:5` | The deck is a fixed 1920 x 1080 slide canvas kept in step with the Claude Slides artifact (export_deck.py); fixed sizes and per-slide inline layout are how that format works, and changing them would break the match |
| F241 (deepseek-coder-v2) Inline styles in HTML | `presentation/deck_source/slides/hiv.html:5` | The deck is a fixed 1920 x 1080 slide canvas kept in step with the Claude Slides artifact (export_deck.py); fixed sizes and per-slide inline layout are how that format works, and changing them would break the match |
| F58 (qwen2.5-coder) Long paragraph without proper line breaks | `presentation/deck_source/slides/hiv.html:12` | Slide text and speaker notes, written to be read aloud; no structural problem |
| F243 (deepseek-coder-v2) Unnecessary data-transition attribute | `presentation/deck_source/slides/how.html:1` | data-transition is read by the Slides format for the fade between slides |
| F59 (qwen2.5-coder) Long paragraph without proper line breaks | `presentation/deck_source/slides/how.html:7` | Slide text and speaker notes, written to be read aloud; no structural problem |
| F60 (qwen2.5-coder) Long paragraph without proper line breaks | `presentation/deck_source/slides/how.html:13` | Slide text and speaker notes, written to be read aloud; no structural problem |
| F61 (qwen2.5-coder) Long paragraph without proper line breaks | `presentation/deck_source/slides/how.html:19` | Slide text and speaker notes, written to be read aloud; no structural problem |
| F244 (deepseek-coder-v2) Inline styles in HTML | `presentation/deck_source/slides/lesson.html:4` | The deck is a fixed 1920 x 1080 slide canvas kept in step with the Claude Slides artifact (export_deck.py); fixed sizes and per-slide inline layout are how that format works, and changing them would break the match |
| F247 (deepseek-coder-v2) The image tag contains inline styles for width and height | `presentation/deck_source/slides/shrinkage.html:5` | The deck is a fixed 1920 x 1080 slide canvas kept in step with the Claude Slides artifact (export_deck.py); fixed sizes and per-slide inline layout are how that format works, and changing them would break the match |
| F248 (deepseek-coder-v2) The image source URL contains a long, random-looking string which is not descriptive of... | `presentation/deck_source/slides/two-scores.html:5` | These /_blob/ addresses are the Slides artifact's image references; export_deck.py swaps each for the real chart via BLOB_MAP.json (lines 73-75) |
| F62 (qwen2.5-coder) Loading environment variables from a file without validation can lead to security risks. | `site_build/build_site.py:54` | .env is the owner's own local file; only SITE_DIR is read from it, and that is checked (lines 65-69) |
| F316 (qwen3-coder) Insecure environment variable handling | `site_build/build_site.py:54` | Values come from the owner's own .env; only SITE_DIR is used |
| F317 (qwen3-coder) Potential path traversal vulnerability | `site_build/build_site.py:58` | SITE_DIR is the owner's own setting; the real gap is the guard, raised as a separate finding |
| F64 (qwen2.5-coder) The DOC_PAGES dictionary keys are hardcoded with file extensions. | `site_build/build_site.py:122` | These are the actual file names; nothing to gain |
| F65 (qwen2.5-coder) The PRESENTATION_FILES dictionary keys are hardcoded with file extensions. | `site_build/build_site.py:130` | These are the actual export names; nothing to gain |
| F318 (qwen3-coder) Hardcoded DPI value | `site_build/build_site.py:198` | 160 dpi is a deliberate choice for crisp charts |
| F320 (qwen3-coder) Potential insecure file copy | `site_build/build_site.py:212` | The fonts come from the project's own folder |
| F251 (deepseek-coder-v2) The function `strip_notebook_scripts` is designed to remove scripts from HTML content,... | `site_build/build_site.py:323` | The pattern removes every script element nbconvert writes, and the build's tests check that no page loads a script (BR-14) |
| F69 (qwen2.5-coder) Using a regular expression to remove scripts without checking their content can lead to... | `site_build/build_site.py:330` | Removing every script is the point (BR-14, security checklist S11 and S24), documented in the docstring; the input is nbconvert's own output |
| F70 (qwen2.5-coder) Using `re.sub` with the `flags=re.S / re.I` can be less efficient than using a more spe... | `site_build/build_site.py:331` | Nine notebook pages; nothing to gain |
| F71 (qwen2.5-coder) The lambda function in `re.sub` can be replaced with a more readable string concatenation. | `site_build/build_site.py:342` | The lambda is deliberate: it stops the back-bar HTML from being read as regex replacement codes |
| F72 (qwen2.5-coder) The string concatenation in `html = html.replace(...)` can be split into multiple lines... | `site_build/build_site.py:343` | One readable line |
| F73 (qwen2.5-coder) The string concatenation in `html = html.replace(...)` can be split into multiple lines... | `site_build/build_site.py:345` | One readable line |
| F74 (qwen2.5-coder) The `except Exception` block catches all exceptions, which can hide bugs and make debug... | `site_build/build_site.py:370` | Deliberate and documented on the line: an unreadable file is treated as 'not our deck', which is safe |
| F322 (qwen3-coder) Inefficient file sorting and processing | `site_build/build_site.py:396` | A few files in presentation/; nothing to gain |
| F76 (qwen2.5-coder) The `text` variable can be assigned in a more concise way. | `site_build/build_site.py:398` | Already one clear line |
| F79 (qwen2.5-coder) The `cover` variable can be assigned in a more concise way. | `site_build/build_site.py:450` | Clear as it is |
| F80 (qwen2.5-coder) The `shutil.copy2` call can be split into multiple lines for better readability. | `site_build/build_site.py:452` | Clear as it is |
| F81 (qwen2.5-coder) The `cover` variable can be assigned in a more concise way. | `site_build/build_site.py:453` | Clear as it is |
| F82 (qwen2.5-coder) The `n_slides` variable can be assigned in a more concise way. | `site_build/build_site.py:455` | Clear as it is |
| F324 (qwen3-coder) Inefficient ZIP file listing | `site_build/build_site.py:458` | About 17 names; nothing to gain |
| F85 (qwen2.5-coder) The `thumb` variable can be assigned in a more concise way. | `site_build/build_site.py:461` | Clear as it is |
| F86 (qwen2.5-coder) The `view_btn` variable can be assigned in a more concise way. | `site_build/build_site.py:462` | Clear as it is |
| F87 (qwen2.5-coder) The `tiles` variable can be assigned in a more concise way. | `site_build/build_site.py:465` | Clear as it is |
| F90 (qwen2.5-coder) Loading JSON data from files without validation. | `site_build/build_site.py:505` | These JSON files are written by the project's own scripts; a broken one stops the build with a clear error |
| F326 (qwen3-coder) Missing error handling for file reading operations | `site_build/build_site.py:507` | If a results file is missing the build should stop, and the error names the file |
| F327 (qwen3-coder) No validation of expected JSON structure | `site_build/build_site.py:511` | The files are written by the project's own scripts; a missing key stops the build with a clear KeyError |
| F94 (qwen2.5-coder) Using a hardcoded string for the `backbar_css` variable. | `site_build/build_site.py:577` | The back bar is deliberately one fixed snippet shared by every page |
| F95 (qwen2.5-coder) Using a hardcoded string for the `back_bar` variable. | `site_build/build_site.py:578` | Same |
| F252 (deepseek-coder-v2) Using a list comprehension to check for specific text in multiple files | `site_build/build_site.py:586` | Short and clear |
| F329 (qwen3-coder) Repeated file reading operations | `site_build/build_site.py:587` | True: each page is read three times, but there are about 12 pages; reading once would be tidier, not needed |
| F330 (qwen3-coder) Potential performance issue with multiple file reads | `site_build/build_site.py:587` | The same point as the previous finding |
| F99 (qwen2.5-coder) Hardcoded timeout. | `site_build/export_deck.py:122` | page.evaluate waits for document.fonts.ready; the extra half-second is a harmless safety margin |
| F102 (qwen2.5-coder) Potential issue with `pic._element.nvPicPr.cNvPr.set( | `site_build/export_deck.py:140` | python-pptx has no public way to set a picture's alt text, so this is the usual workaround |
| F103 (qwen2.5-coder) Redundant file reading. | `site_build/export_deck.py:153` | The viewer is built in a temporary folder that is deleted afterwards, so it has to be copied out |
| F335 (qwen3-coder) Import path manipulation | `site_build/presentation_charts.py:30` | It lets the script run directly as well as with 'python -m'; harmless |
| F105 (qwen2.5-coder) No error handling for file reading. | `site_build/presentation_charts.py:40` | These are the project's own results files; if one is missing the charts should stop, and the error names it |
| F336 (qwen3-coder) Missing error handling for file reading | `site_build/presentation_charts.py:40` | The project's own results files; a missing one should stop the run with its name |
| F106 (qwen2.5-coder) Magic numbers in the ylim calculation. | `site_build/presentation_charts.py:69` | A chart layout value (axis range, bar offset, tick step); naming it would add nothing |
| F337 (qwen3-coder) No error handling for CSV reading | `site_build/presentation_charts.py:84` | Same: the WHO CSV is required, and pandas names it if missing |
| F107 (qwen2.5-coder) Magic numbers in the xticks range. | `site_build/presentation_charts.py:93` | A chart layout value (axis range, bar offset, tick step); naming it would add nothing |
| F338 (qwen3-coder) No error handling for config loading | `site_build/presentation_charts.py:123` | load_config already raises a clear ConfigError |
| F108 (qwen2.5-coder) Magic numbers in the percentile calculation. | `site_build/presentation_charts.py:130` | A chart layout value (axis range, bar offset, tick step); naming it would add nothing |
| F109 (qwen2.5-coder) Magic number in the linspace calculation. | `site_build/presentation_charts.py:132` | A chart layout value (axis range, bar offset, tick step); naming it would add nothing |
| F339 (qwen3-coder) Inefficient model prediction loop | `site_build/presentation_charts.py:134` | 40 grid points over about 600 test rows; a few seconds |
| F112 (qwen2.5-coder) Magic number in the bar width calculation. | `site_build/presentation_charts.py:170` | A chart layout value (axis range, bar offset, tick step); naming it would add nothing |
| F113 (qwen2.5-coder) Magic number in the axhline calculation. | `site_build/presentation_charts.py:172` | A chart layout value (axis range, bar offset, tick step); naming it would add nothing |
| F114 (qwen2.5-coder) Magic number in the bar width calculation. | `site_build/presentation_charts.py:190` | A chart layout value (axis range, bar offset, tick step); naming it would add nothing |
| F115 (qwen2.5-coder) Magic number in the bar width calculation. | `site_build/presentation_charts.py:192` | A chart layout value (axis range, bar offset, tick step); naming it would add nothing |
| F116 (qwen2.5-coder) Magic number in the axhline calculation. | `site_build/presentation_charts.py:194` | A chart layout value (axis range, bar offset, tick step); naming it would add nothing |
| F117 (qwen2.5-coder) Magic number in the ylim calculation. | `site_build/presentation_charts.py:197` | A chart layout value (axis range, bar offset, tick step); naming it would add nothing |
| F118 (qwen2.5-coder) Magic number in the ylim calculation. | `site_build/presentation_charts.py:214` | A chart layout value (axis range, bar offset, tick step); naming it would add nothing |
| F119 (qwen2.5-coder) Magic number in the dpi calculation. | `site_build/presentation_charts.py:229` | A chart layout value (axis range, bar offset, tick step); naming it would add nothing |
| F340 (qwen3-coder) Magic list of functions | `site_build/presentation_charts.py:237` | Nine charts listed in one place is clear |
| F134 (qwen2.5-coder) The `load_config` function call does not handle potential exceptions. | `tests/conftest.py:27` | In a test, a missing or broken file should fail loudly; pytest shows the error |
| F343 (qwen3-coder) No error handling for config loading | `tests/conftest.py:27` | In a test, a missing or broken file should fail loudly; pytest shows the error |
| F135 (qwen2.5-coder) The `pd.read_csv` function call does not handle potential exceptions. | `tests/conftest.py:32` | In a test, a missing or broken file should fail loudly; pytest shows the error |
| F257 (deepseek-coder-v2) Reading CSV directly from config | `tests/conftest.py:32` | In a test, a missing or broken file should fail loudly; pytest shows the error |
| F344 (qwen3-coder) No error handling for CSV loading | `tests/conftest.py:32` | In a test, a missing or broken file should fail loudly; pytest shows the error |
| F136 (qwen2.5-coder) The `dropna` method is called on the entire DataFrame, which can be inefficient for lar... | `tests/conftest.py:38` | About 2,900 rows, once per session |
| F137 (qwen2.5-coder) The `reset_index` method is called with `drop=True`, which can make the code harder to... | `tests/conftest.py:38` | reset_index(drop=True) is the standard idiom |
| F138 (qwen2.5-coder) The test does not check if the values are filled with something other than zero. | `tests/test_cleaning.py:18` | Together with test_no_gaps_left_in_the_inputs, which proves every gap is filled, this is covered |
| F347 (qwen3-coder) Potential false positive in range validation | `tests/test_cleaning.py:25` | True in theory (an all-blank column would pass), but BMI has many valid values and the column is dropped from the model anyway (BR-6) |
| F140 (qwen2.5-coder) The test does not check if the target column has any gaps. | `tests/test_cleaning.py:29` | Rows without a life-expectancy value are dropped before this point (BR-4); a direct test for BR-4 is already planned as the project's item E14 |
| F141 (qwen2.5-coder) The test assumes a fixed length for the DataFrame, which might not be true for all data... | `tests/test_cleaning.py:30` | Deliberate: pinning 2,928 rows makes any change to the dataset fail loudly |
| F142 (qwen2.5-coder) The test assumes a fixed number of unique groups, which might not be true for all datas... | `tests/test_cleaning.py:31` | Deliberate: pinning 183 countries does the same |
| F143 (qwen2.5-coder) Using `next` with a generator expression can be inefficient if the list is large. | `tests/test_config.py:10` | About 22 columns |
| F349 (qwen3-coder) Potential IndexError when no column matches 'life expectancy' | `tests/test_config.py:10` | If the header ever disappeared, StopIteration would fail the test loudly, which is the right outcome |
| F144 (qwen2.5-coder) List comprehension with a conditional can be less efficient than using a filter. | `tests/test_config.py:11` | About 22 columns |
| F350 (qwen3-coder) Potential encoding issue with markdown file reading | `tests/test_disaster_recovery.py:12` | In a test, a missing or broken file should fail loudly; that is the desired outcome |
| F148 (qwen2.5-coder) The test checks for 'analysis.{script.stem}' in the disaster recovery document, but the... | `tests/test_disaster_recovery.py:19` | The recovery document names scripts in the 'python -m analysis.x' form, which is how they are run; the test checks that form |
| F351 (qwen3-coder) Hardcoded script names may become outdated | `tests/test_disaster_recovery.py:20` | The analysis scripts are discovered from the folder; only the four top-level scripts are listed, deliberately |
| F149 (qwen2.5-coder) The code does not handle the case where no milestones are found in the documentation. | `tests/test_disaster_recovery.py:31` | In a test, a missing or broken file should fail loudly; that is the desired outcome |
| F352 (qwen3-coder) No handling of regex match failure for milestone extraction | `tests/test_disaster_recovery.py:31` | In a test, a missing or broken file should fail loudly; that is the desired outcome |
| F150 (qwen2.5-coder) The code does not handle the case where the 'Last reviewed at milestone' is not found i... | `tests/test_disaster_recovery.py:32` | In a test, a missing or broken file should fail loudly; that is the desired outcome |
| F353 (qwen3-coder) No handling of regex match failure for reviewed milestone | `tests/test_disaster_recovery.py:32` | In a test, a missing or broken file should fail loudly; that is the desired outcome |
| F354 (qwen3-coder) No handling of missing file in checksum verification | `tests/test_disaster_recovery.py:39` | In a test, a missing or broken file should fail loudly; that is the desired outcome |
| F151 (qwen2.5-coder) The code reads the entire file into memory to calculate the checksum. | `tests/test_disaster_recovery.py:41` | The files are a few hundred KB |
| F355 (qwen3-coder) Inefficient checksum calculation for large files | `tests/test_disaster_recovery.py:41` | The files are a few hundred KB |
| F152 (qwen2.5-coder) The test function name 'test_redistribution_restricted_data_is_not_tracked' is long and... | `tests/test_disaster_recovery.py:49` | Long, but it says exactly what is tested |
| F356 (qwen3-coder) Potential false negative in group disjointness test | `tests/test_evaluation.py:13` | GroupKFold guarantees each country is tested exactly once; the test checks the property that matters, no overlap |
| F154 (qwen2.5-coder) Using `next(GroupKFold(5).split(x, y, groups))` will only use the first fold. | `tests/test_evaluation.py:21` | Deliberately a quick check; the full five-fold scores are computed and tested elsewhere (BR-9) |
| F261 (deepseek-coder-v2) Using `n_jobs=-1` can lead to performance issues on some systems | `tests/test_evaluation.py:22` | Using every core makes the test faster |
| F357 (qwen3-coder) Hardcoded random_state value | `tests/test_evaluation.py:22` | A fixed seed keeps the test repeatable |
| F156 (qwen2.5-coder) The `fit_transform` method is called on the entire dataset, which might be inefficient... | `tests/test_leak_free_clipping.py:12` | About 2,900 rows; under a second |
| F157 (qwen2.5-coder) The `transform` method is called on the test data with extreme values, which might be i... | `tests/test_leak_free_clipping.py:25` | 50 rows |
| F158 (qwen2.5-coder) The `winsorize` function is called on the entire dataset, which might be inefficient if... | `tests/test_leak_free_clipping.py:33` | 100 values |
| F361 (qwen3-coder) Missing error handling for JSON parsing | `tests/test_notebooks.py:16` | In a test, a missing or broken file should fail loudly; that is the desired outcome |
| F263 (deepseek-coder-v2) Checking if code cells have outputs is inefficient | `tests/test_notebooks.py:18` | Nine notebooks |
| F159 (qwen2.5-coder) The list comprehension for `executed` cells is not efficient. | `tests/test_notebooks.py:19` | Nine notebooks |
| F362 (qwen3-coder) Inconsistent threshold for saved outputs | `tests/test_notebooks.py:20` | 'At least half the cells have outputs' is a deliberate rough check that a notebook was run and saved, not a precise rule |
| F363 (qwen3-coder) Inefficient nested loop for error detection | `tests/test_notebooks.py:21` | Nine notebooks |
| F160 (qwen2.5-coder) The list comprehension for `errors` is not efficient. | `tests/test_notebooks.py:22` | Nine notebooks |
| F161 (qwen2.5-coder) The line is too long and can be split for better readability. | `tests/test_notebooks.py:29` | Readable as it is |
| F162 (qwen2.5-coder) The line is too long and can be split for better readability. | `tests/test_notebooks.py:30` | Readable as it is |
| F163 (qwen2.5-coder) The line is too long and can be split for better readability. | `tests/test_notebooks.py:31` | Readable as it is |
| F164 (qwen2.5-coder) Lack of error handling for file reading. | `tests/test_results_and_docs.py:13` | In a test, a missing or broken file should fail loudly; that is the desired outcome |
| F365 (qwen3-coder) Missing error handling for file operations | `tests/test_results_and_docs.py:14` | In a test, a missing or broken file should fail loudly; that is the desired outcome |
| F165 (qwen2.5-coder) Lack of error handling for file reading. | `tests/test_results_and_docs.py:18` | In a test, a missing or broken file should fail loudly; that is the desired outcome |
| F366 (qwen3-coder) Missing error handling for file operations | `tests/test_results_and_docs.py:19` | In a test, a missing or broken file should fail loudly; that is the desired outcome |
| F367 (qwen3-coder) Inconsistent error handling for missing files | `tests/test_results_and_docs.py:25` | In a test, a missing or broken file should fail loudly; that is the desired outcome |
| F167 (qwen2.5-coder) Hardcoded range for test_r2. | `tests/test_results_and_docs.py:29` | Deliberate: a test pins the exact expected value or text, so any drift fails it (BR-12) |
| F368 (qwen3-coder) Hardcoded numerical thresholds may be brittle | `tests/test_results_and_docs.py:30` | Deliberate: a test pins the exact expected value or text, so any drift fails it (BR-12) |
| F168 (qwen2.5-coder) Hardcoded range for cv_r2_mean. | `tests/test_results_and_docs.py:31` | Deliberate: a test pins the exact expected value or text, so any drift fails it (BR-12) |
| F369 (qwen3-coder) Hardcoded numerical thresholds may be brittle | `tests/test_results_and_docs.py:31` | Deliberate: a test pins the exact expected value or text, so any drift fails it (BR-12) |
| F169 (qwen2.5-coder) Hardcoded string format in README check. | `tests/test_results_and_docs.py:38` | Deliberate: a test pins the exact expected value or text, so any drift fails it (BR-12) |
| F170 (qwen2.5-coder) Hardcoded string format in README check. | `tests/test_results_and_docs.py:39` | Deliberate: a test pins the exact expected value or text, so any drift fails it (BR-12) |
| F171 (qwen2.5-coder) Hardcoded string format in FINDINGS check. | `tests/test_results_and_docs.py:45` | Deliberate: a test pins the exact expected value or text, so any drift fails it (BR-12) |
| F172 (qwen2.5-coder) Hardcoded string format in FINDINGS check. | `tests/test_results_and_docs.py:46` | Deliberate: a test pins the exact expected value or text, so any drift fails it (BR-12) |
| F173 (qwen2.5-coder) Hardcoded string format in DOCUMENTATION check. | `tests/test_results_and_docs.py:53` | Deliberate: a test pins the exact expected value or text, so any drift fails it (BR-12) |
| F174 (qwen2.5-coder) Hardcoded string format in DOCUMENTATION check. | `tests/test_results_and_docs.py:55` | Deliberate: a test pins the exact expected value or text, so any drift fails it (BR-12) |
| F175 (qwen2.5-coder) Hardcoded string format in DOCUMENTATION check. | `tests/test_results_and_docs.py:57` | Deliberate: a test pins the exact expected value or text, so any drift fails it (BR-12) |
| F176 (qwen2.5-coder) Importing pandas and pytest inside the function. | `tests/test_results_and_docs.py:63` | Local imports in a test that can be skipped is fine |
| F178 (qwen2.5-coder) Hardcoded column names in the assertion. | `tests/test_results_and_docs.py:72` | Deliberate: a test pins the exact expected value or text, so any drift fails it (BR-12) |
| F179 (qwen2.5-coder) Hardcoded column names in the assertion. | `tests/test_results_and_docs.py:73` | Deliberate: a test pins the exact expected value or text, so any drift fails it (BR-12) |
| F180 (qwen2.5-coder) Hardcoded column names in the assertion. | `tests/test_results_and_docs.py:74` | Deliberate: a test pins the exact expected value or text, so any drift fails it (BR-12) |
| F264 (deepseek-coder-v2) Potential performance bottleneck | `tests/test_results_and_docs.py:78` | One small JSON file read once |
| F374 (qwen3-coder) Missing error handling for JSON parsing | `tests/test_results_and_docs.py:82` | In a test, a missing or broken file should fail loudly; that is the desired outcome |
| F181 (qwen2.5-coder) Hardcoded keys in the assertion. | `tests/test_results_and_docs.py:83` | Deliberate: a test pins the exact expected value or text, so any drift fails it (BR-12) |
| F182 (qwen2.5-coder) Hardcoded keys in the assertion. | `tests/test_results_and_docs.py:84` | Deliberate: a test pins the exact expected value or text, so any drift fails it (BR-12) |
| F183 (qwen2.5-coder) Hardcoded keys in the assertion. | `tests/test_results_and_docs.py:85` | Deliberate: a test pins the exact expected value or text, so any drift fails it (BR-12) |
| F184 (qwen2.5-coder) Hardcoded keys in the assertion. | `tests/test_results_and_docs.py:86` | Deliberate: a test pins the exact expected value or text, so any drift fails it (BR-12) |
| F185 (qwen2.5-coder) Using `subprocess.run` with `capture_output=True` and `text=True` can be slow for large... | `tests/test_site_build.py:13` | The build prints a few lines |
| F186 (qwen2.5-coder) The error message check is case-sensitive. | `tests/test_site_build.py:20` | The message is fixed text written by the build itself, so its case can't vary |
| F376 (qwen3-coder) Hardcoded directory names in test | `tests/test_site_build.py:28` | Deliberate: a test pins the exact expected value or text, so any drift fails it (BR-12) |
| F377 (qwen3-coder) Hardcoded file paths in test | `tests/test_site_build.py:30` | Deliberate: a test pins the exact expected value or text, so any drift fails it (BR-12) |
| F187 (qwen2.5-coder) Using `re.sub` with `flags=re.S` can be slow for large inputs. | `tests/test_site_build.py:37` | One page |
| F189 (qwen2.5-coder) The link check does not handle absolute URLs. | `tests/test_site_build.py:55` | By design: absolute links go to GitHub; the check is about relative links between built pages |
| F190 (qwen2.5-coder) The variable name `pres` is not descriptive. | `tests/test_site_build.py:72` | Short-lived local name for the presentation folder; clear in context |
| F191 (qwen2.5-coder) Creating multiple `matplotlib` figures in a loop can be slow. | `tests/test_site_build.py:79` | Two small test PDFs |
| F380 (qwen3-coder) Hardcoded file names in test assertions | `tests/test_site_build.py:94` | Deliberate: a test pins the exact expected value or text, so any drift fails it (BR-12) |
| F192 (qwen2.5-coder) The check for `titles[0].lower().startswith( | `tests/test_site_build.py:105` | The line before checks every title is present (all(titles)) |
| F194 (qwen2.5-coder) RandomForestRegressor is instantiated with n_jobs=-1, which can lead to excessive resou... | `train_model.py:60` | Line 60 only passes n_jobs through (default None); using every core in a local training script is intended |
| F268 (deepseek-coder-v2) Group column check should be case-insensitive | `train_model.py:74` | Headers are normalised the same way everywhere, and validate_schema reports a mismatched name clearly (BR-5) |
| F382 (qwen3-coder) Redundant KFold creation | `train_model.py:122` | True, a second unshuffled KFold is built (lines 120, 122), but it is cheap and clear |
| F384 (qwen3-coder) Potential path traversal vulnerability | `train_model.py:254` | source_csv comes from the owner's own config file, not from outside input |
| F198 (qwen2.5-coder) The code reads the CSV file multiple times, which can be inefficient. | `train_model.py:255` | The raw CSV is re-read on purpose to see the data before imputation; A few thousand rows; this costs nothing measurable |
| F385 (qwen3-coder) Inefficient groupby operation on large datasets | `train_model.py:257` | A few thousand rows; this costs nothing measurable |
| F199 (qwen2.5-coder) The code uses a magic number for the bin edges in pd.cut. | `train_model.py:260` | The bins are labelled right after (0, 1, 2+), which explains them |
| F200 (qwen2.5-coder) Using `n_jobs=-1` in `rf_pipeline` can lead to excessive resource usage. | `train_model.py:303` | Using every core for a local training run is intended |
| F386 (qwen3-coder) Hardcoded model names may cause inconsistencies | `train_model.py:310` | The name appears twice in one function; a constant would be tidier but it is fine |
| F203 (qwen2.5-coder) Using `pd.Series(np.abs(err)).groupby(groups).mean().sort_values(ascending=False)` is i... | `train_model.py:323` | A few thousand rows; this costs nothing measurable |
| F204 (qwen2.5-coder) Reindexing `other` in each iteration. | `train_model.py:340` | Four models; nothing to gain |
| F389 (qwen3-coder) Potential empty set intersection leading to unexpected behavior | `train_model.py:344` | As the model itself says, an empty set is handled |
| F206 (qwen2.5-coder) Saving the model using `joblib.dump` without encryption. | `train_model.py:450` | The model is built from public data and holds no secrets; encryption adds nothing |
| F391 (qwen3-coder) Potential exposure of sensitive data in metadata | `train_model.py:483` | Clip limits are summary numbers from public data, not sensitive |
| F210 (qwen2.5-coder) Calculating partial dependence for each top feature. | `train_model.py:527` | Three features; nothing to gain |
| F212 (qwen2.5-coder) Building the missingness report. | `train_model.py:551` | A few thousand rows; this costs nothing measurable |
| F213 (qwen2.5-coder) The parameter grid is kept intentionally small for quick execution, but this might limi... | `tune_hyperparameters.py:50` | Deliberately small so a run takes about a minute; the docstring says how to widen it |
| F393 (qwen3-coder) No handling of empty DataFrame after dropna | `tune_hyperparameters.py:69` | Imputation leaves no gaps (BR-3), so dropna can't empty the table in practice |
| F216 (qwen2.5-coder) The code does not handle potential errors when loading the dataset. | `tune_hyperparameters.py:70` | A missing CSV raises FileNotFoundError naming the path, which is clear enough for a local script |
| F394 (qwen3-coder) Inefficient calculation of grid combinations | `tune_hyperparameters.py:107` | math.prod would be tidier, but the loop is clear |
| F217 (qwen2.5-coder) The `GridSearchCV` is set to use all available CPU cores (`n_jobs=-1`), which might lea... | `tune_hyperparameters.py:120` | Using every core for an occasional local tuning run is intended |
| F397 (qwen3-coder) Complex one-liner for result building | `tune_hyperparameters.py:154` | One readable line |
| F271 (deepseek-coder-v2) Inefficient computation of rank comparison | `tune_hyperparameters.py:160` | Comparing 36 parameter sets; nothing to gain |
| F272 (deepseek-coder-v2) Unnecessary complexity in rank comparison handling | `tune_hyperparameters.py:179` | The comparison code is short and commented |
| F218 (qwen2.5-coder) The code does not handle potential errors when writing the tuning results to a file. | `tune_hyperparameters.py:196` | An OS error naming the file is clear enough |
| F399 (qwen3-coder) No error handling for JSON write operation | `tune_hyperparameters.py:196` | An OS error naming the file is clear enough |

## Wrong

The model misread the code. Kept as the learning record.

| Model's point | Location | Why it's wrong |
|---|---|---|
| F2 (qwen2.5-coder) NAME_MAP dictionary is quite long and could be split into multiple lines for better rea... | `analysis/external_data.py:59` | The map already has one entry per line |
| F3 (qwen2.5-coder) str(r['location_inc']).split(',') | `analysis/external_data.py:96` | The value is wrapped in str() first, so split() always works |
| F273 (qwen3-coder) Potential for incorrect data processing when splitting location_inc | `analysis/external_data.py:96` | Each name is stripped (line 97), and anything that doesn't match a WHO country is filtered out (line 103) |
| F4 (qwen2.5-coder) e = e[e['Start Year'] >= min(YEARS)] & (e['Start Year'] <= max(YEARS)) | `analysis/external_data.py:109` | & with brackets is the standard pandas way to combine conditions (and the line was misquoted) |
| F276 (qwen3-coder) Potential division by zero in volatility calculation | `analysis/external_data.py:132` | Already handled: a zero spread gives inf or NaN, and line 133 turns inf into NaN, which the median skips |
| F278 (qwen3-coder) Potential overflow in log1p calculation | `analysis/external_data.py:148` | log1p of a death count can't overflow; counts are far below float limits |
| F10 (qwen2.5-coder) top = out.groupby('Country')[['battle_deaths', 'epidemic_deaths']].sum() | `analysis/external_data.py:159` | Two columns are selected, so the double brackets are needed |
| F11 (qwen2.5-coder) Hardcoded list of mislabeled countries | `analysis/fairness_check.py:43` | The six names are public facts (IMF/OECD classification), documented as BR-11; nothing secret |
| F12 (qwen2.5-coder) Magic numbers for bootstrap iterations | `analysis/fairness_check.py:51` | N_BOOT is already a named constant (line 49) |
| F279 (qwen3-coder) Inconsistent use of n_jobs parameter in rf_pipeline | `analysis/fairness_check.py:62` | Every fold's model is built the same way with n_jobs=-1; there is no inconsistency |
| F13 (qwen2.5-coder) Parallel processing not utilized | `analysis/fairness_check.py:63` | Each forest already uses every core (n_jobs=-1, line 62) |
| F14 (qwen2.5-coder) Random state generation in bootstrap | `analysis/fairness_check.py:122` | The generator is seeded with 42 (line 115), so the per-sample seeds and the whole bootstrap are reproducible |
| F281 (qwen3-coder) Inconsistent data handling between raw and processed data | `analysis/fairness_check.py:140` | Both use the same rows: those with a life-expectancy value. Imputation leaves no gaps, so dropna removes nothing more |
| F282 (qwen3-coder) Potential data leakage in label correction | `analysis/fairness_check.py:147` | Status is not a model input (docstring, line 22); the corrected labels only group the results, so nothing can leak |
| F284 (qwen3-coder) Potential division by zero in ratio calculation | `analysis/interval_calibration.py:46` | half is floored at 1e-9 on the line flagged, so the division can't be by zero |
| F285 (qwen3-coder) Inconsistent use of data subsets in cross-validation | `analysis/interval_calibration.py:88` | Choosing k on the other folds and applying it to the held-out fold is the cross-fitting the docstring describes; it is what keeps the band honest |
| F286 (qwen3-coder) Potential inconsistency in group assignment during cross-validation | `analysis/interval_calibration.py:93` | Group labels are fixed per country (source Status plus the six corrections, BR-11), not learned from the data, so there is nothing to keep consistent across folds |
| F287 (qwen3-coder) Redundant computation of factors | `analysis/interval_calibration.py:106` | Line 106 is the factor for all countries; lines 108-109 are one per group. Different numbers |
| F18 (qwen2.5-coder) Variable names are not consistent with PEP 8 naming conventions. | `analysis/leak_check.py:42` | The names are lower case with underscores, which is PEP 8 |
| F20 (qwen2.5-coder) Using `winsorize_df` on the entire dataset can be computationally expensive. | `analysis/leak_check.py:48` | Deliberate: this script reproduces the old leaky pipeline (variants A and C) to measure the leak, as its docstring explains |
| F21 (qwen2.5-coder) Using `winsorize` on the target variable can be computationally expensive. | `analysis/leak_check.py:51` | Deliberate: this script reproduces the old leaky pipeline (variants A and C) to measure the leak, as its docstring explains |
| F222 (deepseek-coder-v2) The target clipping is incorrectly using the winsorize limits from all rows, which can... | `analysis/leak_check.py:51` | Deliberate: this script reproduces the old leaky pipeline (variants A and C) to measure the leak, as its docstring explains |
| F223 (deepseek-coder-v2) The target clipping is incorrectly using the winsorize limits from all rows, which can... | `analysis/leak_check.py:51` | Deliberate: this script reproduces the old leaky pipeline (variants A and C) to measure the leak, as its docstring explains (the same finding raised twice) |
| F289 (qwen3-coder) Target clipping uses hardcoded limits instead of config values | `analysis/leak_check.py:51` | The limits do come from the config; (0.0, 0.0) is only the fallback when none are set |
| F22 (qwen2.5-coder) Dictionary keys are not consistent with PEP 8 naming conventions. | `analysis/leak_check.py:60` | These are string dictionary keys; PEP 8 naming doesn't apply |
| F23 (qwen2.5-coder) Splitting the dataset using `train_test_split` can be inefficient. | `analysis/leak_check.py:67` | train_test_split is the standard, cheap way to split |
| F290 (qwen3-coder) Train/test split uses random_state but not for reproducible group CV | `analysis/leak_check.py:67` | GroupKFold doesn't shuffle, so it is already reproducible and has no random_state to set |
| F24 (qwen2.5-coder) Fitting and predicting within the loop can be inefficient. | `analysis/leak_check.py:73` | Each fold has to train its own model; that is what cross-validation is |
| F291 (qwen3-coder) Redundant model creation in cross-validation loop | `analysis/leak_check.py:73` | Each fold needs a freshly trained model; reusing one would leak training data across folds |
| F26 (qwen2.5-coder) Using a list comprehension to create `limits` can be inefficient for large datasets. | `analysis/outside_data_check.py:62` | The list has one entry per input (13 to 18); there is nothing to vectorise |
| F27 (qwen2.5-coder) Creating a new pipeline for each fold can be inefficient. | `analysis/outside_data_check.py:72` | Each fold must train its own model, or held-out countries would leak into training |
| F224 (deepseek-coder-v2) The assertion `assert df[EXTRA["+all"]].notna().all().all(), "every WHO country-year mu... | `analysis/outside_data_check.py:85` | EXTRA['+all'] lists every outside column, and a missing column would stop the merge result with a KeyError anyway |
| F293 (qwen3-coder) Inconsistent data validation approach | `analysis/outside_data_check.py:85` | The assertion on line 85 runs right after the merge and is exactly that check |
| F294 (qwen3-coder) Inefficient bootstrap sampling | `analysis/outside_data_check.py:123` | The draws use rng.integers with replacement, which is the standard bootstrap; there is no permutation |
| F30 (qwen2.5-coder) Creating a new pipeline for each fold can be inefficient. | `analysis/outside_data_check.py:141` | Each fold must train its own model |
| F295 (qwen3-coder) Potential data leakage in permutation importance | `analysis/outside_data_check.py:146` | Permuting a column within the held-out fold is how permutation importance works; it can't leak training data |
| F298 (qwen3-coder) Linear regression model fitted on inner predictions but applied to outer test predictions | `analysis/shrinkage_check.py:109` | Learning the correction on inner out-of-fold predictions and applying it to the outer held-out countries is the nested design the docstring describes; it is what makes the test honest |
| F299 (qwen3-coder) Linear regression prediction applied to test set predictions without proper reshaping | `analysis/shrinkage_check.py:114` | p is reshaped to 2D on that line: p.reshape(-1, 1) |
| F32 (qwen2.5-coder) Using a list for `zero_as_null` may not be the most efficient data structure. | `config_loader.py:41` | zero_as_null is only looped over, never searched, and a set would lose its order |
| F303 (qwen3-coder) Missing validation for required fields in dataset config | `config_loader.py:72` | A missing name or source_csv raises KeyError, which line 114 turns into a ConfigError naming the key |
| F304 (qwen3-coder) Inconsistent list initialization pattern | `config_loader.py:82` | Every list field uses default_factory; the 'or []' in load_config handles an explicit null in the YAML, a different job |
| F34 (qwen2.5-coder) Using a dictionary for `winsorize_limits` may not be the most efficient data structure. | `config_loader.py:91` | There is no KeyError risk: the one lookup uses .get() with a default (data_prep.py:153) |
| F35 (qwen2.5-coder) The `config_path` field is not included in the `__init__` method of `DatasetConfig`. | `config_loader.py:112` | config_path is a dataclass field, so it is in the generated __init__ (line 49) |
| F36 (qwen2.5-coder) Using a set for `normalized` and `renamed` may not be the most efficient data structure. | `config_loader.py:134` | Only membership is checked here, so order doesn't matter and a set is the right choice |
| F37 (qwen2.5-coder) Using a set for `renamed` may not be the most efficient data structure. | `config_loader.py:135` | Same: membership only, a set is right |
| F227 (deepseek-coder-v2) Potential off-by-one error in range calculation for range_as_null | `data_prep.py:37` | range_as_null bounds are value limits (e.g. BMI 10-50, BR-2), not row counts; there is no row arithmetic here |
| F231 (deepseek-coder-v2) Potential off-by-one error in fit method of FoldWinsorizer | `data_prep.py:135` | int(lo * n) deliberately matches scipy's winsorize definition (BR-7) and is proven by test_leak_free_clipping.py |
| F309 (qwen3-coder) Potential division by zero in fit method of FoldWinsorizer | `data_prep.py:135` | There is no division; a fold with zero training rows never happens (5-fold GroupKFold) |
| F310 (qwen3-coder) Incorrect handling of edge case when lo=0 in FoldWinsorizer | `data_prep.py:140` | -inf when no lower limit is configured is correct: it means 'never clip', which is what a 0 limit should do for unseen rows |
| F311 (qwen3-coder) Incorrect handling of edge case when hi=0 in FoldWinsorizer | `data_prep.py:141` | +inf when no upper limit is configured is correct, for the same reason |
| F46 (qwen2.5-coder) The transform method uses np.clip, which can be inefficient for large DataFrames. | `data_prep.py:146` | np.clip is NumPy's vectorised clip, the efficient way to do this |
| F47 (qwen2.5-coder) The list comprehension in fold_winsorizer can be inefficient for large DataFrames. | `data_prep.py:153` | A list comprehension over 13 predictors has no measurable cost |
| F313 (qwen3-coder) Potential security vulnerability from hardcoded blob URL | `presentation/deck_source/slides/band.html:5` | These /_blob/ addresses are the Slides artifact's image references; export_deck.py swaps each for the real chart via BLOB_MAP.json (lines 73-75); nothing secret is exposed |
| F235 (deepseek-coder-v2) Impossible values in BMI are incorrectly described as easy to see | `presentation/deck_source/slides/data.html:7` | The slide says blank values are easy to see; impossible BMI values are a separate card, described as a problem |
| F50 (qwen2.5-coder) The text is not wrapped in a paragraph tag. | `presentation/deck_source/slides/didnt-help.html:7` | Lines 7-9 are already <p> paragraphs |
| F51 (qwen2.5-coder) The text is not wrapped in a paragraph tag. | `presentation/deck_source/slides/didnt-help.html:8` | Already a <p> paragraph |
| F52 (qwen2.5-coder) The text is not wrapped in a paragraph tag. | `presentation/deck_source/slides/didnt-help.html:9` | Already a <p> paragraph |
| F53 (qwen2.5-coder) The text is not wrapped in a paragraph tag. | `presentation/deck_source/slides/didnt-help.html:13` | Line 13 is the slide's speaker notes, inside <aside>, which is the format the deck uses |
| F238 (deepseek-coder-v2) Inline styles | `presentation/deck_source/slides/fairness.html:5` | There is no inline style on that line; it is a card with a class |
| F242 (deepseek-coder-v2) Use of inline styles | `presentation/deck_source/slides/honest.html:10` | There is no inline style on that line |
| F245 (deepseek-coder-v2) The style attribute is used for inline CSS, which is less efficient than using a separa... | `presentation/deck_source/slides/next.html:7` | There is no inline style on that line; it is a card with a class |
| F246 (deepseek-coder-v2) Unnecessary span elements in the footer | `presentation/deck_source/slides/question.html:10` | The spans are needed: the second one receives the page number from CSS (.pg::before, deck.css line 40) |
| F249 (deepseek-coder-v2) Inline styles | `presentation/deck_source/slides/verdict.html:10` | There is no inline style on that line |
| F63 (qwen2.5-coder) The check for the portfolio root directory is case-sensitive. | `site_build/build_site.py:65` | The check lower-cases the name first: SITE_DIR.name.lower() |
| F66 (qwen2.5-coder) The DOC_PAGE string is very long and not split into multiple lines. | `site_build/build_site.py:160` | DOC_PAGE is already a multi-line string |
| F67 (qwen2.5-coder) The color constants are hardcoded as strings. | `site_build/build_site.py:182` | The colours are already named constants in one place (line 183), which is the fix suggested |
| F68 (qwen2.5-coder) The showdown function sorts the list twice. | `site_build/build_site.py:203` | The list is sorted once |
| F319 (qwen3-coder) Missing error handling for directory creation | `site_build/build_site.py:209` | mkdir raises an error if it fails; there is nothing silent to check |
| F75 (qwen2.5-coder) The `except Exception` block can lead to performance issues if exceptions are raised fr... | `site_build/build_site.py:370` | A handful of files are checked once per build; exceptions cost nothing here |
| F321 (qwen3-coder) Potential XML injection vulnerability | `site_build/build_site.py:376` | It reads text from the owner's own exported deck with a regex; nothing is parsed as XML or run |
| F77 (qwen2.5-coder) The `except Exception` block catches all exceptions, which can hide bugs and make debug... | `site_build/build_site.py:412` | There is no except block at this line; the model misread the file |
| F78 (qwen2.5-coder) The `except Exception` block can lead to performance issues if exceptions are raised fr... | `site_build/build_site.py:412` | There is no except block at this line; the model misread the file |
| F323 (qwen3-coder) Potential path traversal vulnerability | `site_build/build_site.py:418` | Nothing is extracted from the zip: it is written (line 418) and only its names are counted (line 458), so no path can escape |
| F83 (qwen2.5-coder) The `except Exception` block catches all exceptions, which can hide bugs and make debug... | `site_build/build_site.py:456` | There is no except block at this line; the model misread the file |
| F84 (qwen2.5-coder) The `except Exception` block can lead to performance issues if exceptions are raised fr... | `site_build/build_site.py:456` | There is no except block at this line; the model misread the file |
| F88 (qwen2.5-coder) The `except Exception` block catches all exceptions, which can hide bugs and make debug... | `site_build/build_site.py:498` | There is no except block at this line; the model misread the file |
| F89 (qwen2.5-coder) The `except Exception` block can lead to performance issues if exceptions are raised fr... | `site_build/build_site.py:498` | There is no except block at this line; the model misread the file |
| F325 (qwen3-coder) Potential regex injection in document links | `site_build/build_site.py:498` | The pattern [^":#/]+ can't backtrack badly; it runs in linear time |
| F91 (qwen2.5-coder) Reading only the 'Year' column from a CSV file. | `site_build/build_site.py:507` | It already reads only the Year column (usecols=['Year']) |
| F92 (qwen2.5-coder) Using `dict(showdown(diag))` to convert a generator to a dictionary. | `site_build/build_site.py:518` | showdown() returns a list of (name, score) pairs; dict() of that is exactly what is wanted |
| F93 (qwen2.5-coder) Creating the `SITE_DIR` directory without checking if it already exists. | `site_build/build_site.py:521` | It uses mkdir(parents=True, exist_ok=True), which is the suggested fix |
| F328 (qwen3-coder) Inconsistent use of f-strings vs string formatting | `site_build/build_site.py:526` | Every value uses an f-string |
| F96 (qwen2.5-coder) Raising a `SystemExit` exception without providing a meaningful error message. | `site_build/build_site.py:590` | The SystemExit carries a clear message listing the pages |
| F334 (qwen3-coder) Potential path traversal vulnerability | `site_build/export_deck.py:123` | n is the number of slides just built, so the index can't go out of range; nothing here touches a path |
| F100 (qwen2.5-coder) Missing import for `Presentation`. | `site_build/export_deck.py:130` | Presentation is imported inside the function (line 131), so the optional package is only needed when exporting |
| F101 (qwen2.5-coder) Missing import for `Emu`. | `site_build/export_deck.py:132` | Emu is imported inside the function (line 132) |
| F104 (qwen2.5-coder) Using 'Agg' backend for matplotlib can be slow for complex plots. | `site_build/presentation_charts.py:24` | Agg is matplotlib's standard backend for writing image files; it is the fast choice, not a slow one |
| F110 (qwen2.5-coder) Magic number in the slicing operation. | `site_build/presentation_charts.py:150` | There is no number here: [::-1] just reverses the list |
| F111 (qwen2.5-coder) Magic number in the slicing operation. | `site_build/presentation_charts.py:151` | Same: [::-1] reverses the list |
| F254 (deepseek-coder-v2) The use of `style(ax)` within a list comprehension can be optimized for performance | `site_build/presentation_charts.py:170` | style(ax) is called once per chart panel, not once per bar |
| F120 (qwen2.5-coder) Potential XSS vulnerability from ${backbar_css} | `site_build/site_template.html:9` | Every placeholder is filled by the build from the project's own saved results (formatted numbers, fixed strings); nothing comes from a visitor or outside source, so there is nothing to inject |
| F121 (qwen2.5-coder) Potential XSS vulnerability from ${n_countries} | `site_build/site_template.html:11` | Every placeholder is filled by the build from the project's own saved results (formatted numbers, fixed strings); nothing comes from a visitor or outside source, so there is nothing to inject |
| F122 (qwen2.5-coder) Potential XSS vulnerability from ${years} | `site_build/site_template.html:91` | Every placeholder is filled by the build from the project's own saved results (formatted numbers, fixed strings); nothing comes from a visitor or outside source, so there is nothing to inject |
| F255 (deepseek-coder-v2) The placeholder syntax `${...}` is used for dynamic content, but the description in the... | `site_build/site_template.html:92` | The description meta tag (line 11) is closed correctly; line 92 is the page heading |
| F123 (qwen2.5-coder) Potential XSS vulnerability from ${n_rows} | `site_build/site_template.html:93` | Every placeholder is filled by the build from the project's own saved results (formatted numbers, fixed strings); nothing comes from a visitor or outside source, so there is nothing to inject |
| F124 (qwen2.5-coder) Potential XSS vulnerability from ${n_countries} | `site_build/site_template.html:93` | Every placeholder is filled by the build from the project's own saved results (formatted numbers, fixed strings); nothing comes from a visitor or outside source, so there is nothing to inject |
| F125 (qwen2.5-coder) Potential XSS vulnerability from ${github} | `site_build/site_template.html:99` | Every placeholder is filled by the build from the project's own saved results (formatted numbers, fixed strings); nothing comes from a visitor or outside source, so there is nothing to inject |
| F126 (qwen2.5-coder) Potential XSS vulnerability from ${r2_random} | `site_build/site_template.html:104` | Every placeholder is filled by the build from the project's own saved results (formatted numbers, fixed strings); nothing comes from a visitor or outside source, so there is nothing to inject |
| F127 (qwen2.5-coder) Potential XSS vulnerability from ${r2_group} | `site_build/site_template.html:105` | Every placeholder is filled by the build from the project's own saved results (formatted numbers, fixed strings); nothing comes from a visitor or outside source, so there is nothing to inject |
| F128 (qwen2.5-coder) Potential XSS vulnerability from ${miss_random} | `site_build/site_template.html:106` | Every placeholder is filled by the build from the project's own saved results (formatted numbers, fixed strings); nothing comes from a visitor or outside source, so there is nothing to inject |
| F129 (qwen2.5-coder) Potential XSS vulnerability from ${miss_group} | `site_build/site_template.html:106` | Every placeholder is filled by the build from the project's own saved results (formatted numbers, fixed strings); nothing comes from a visitor or outside source, so there is nothing to inject |
| F130 (qwen2.5-coder) Potential XSS vulnerability from ${hiv_share} | `site_build/site_template.html:107` | Every placeholder is filled by the build from the project's own saved results (formatted numbers, fixed strings); nothing comes from a visitor or outside source, so there is nothing to inject |
| F131 (qwen2.5-coder) Potential XSS vulnerability from ${miss_group_1} | `site_build/site_template.html:120` | Every placeholder is filled by the build from the project's own saved results (formatted numbers, fixed strings); nothing comes from a visitor or outside source, so there is nothing to inject |
| F132 (qwen2.5-coder) Potential XSS vulnerability from ${miss_random_1} | `site_build/site_template.html:121` | Every placeholder is filled by the build from the project's own saved results (formatted numbers, fixed strings); nothing comes from a visitor or outside source, so there is nothing to inject |
| F256 (deepseek-coder-v2) The R^2 value is incorrectly formatted | `site_build/site_template.html:135` | ${r2_random} is a template placeholder that the build replaces with the number; the $ never reaches the page |
| F341 (qwen3-coder) Potential path traversal vulnerability | `tests/conftest.py:12` | Finding the project folder from the test file's own location is the normal way; there is no outside input |
| F133 (qwen2.5-coder) The import statement for `config_loader` is not alphabetized. | `tests/conftest.py:15` | It is the only project import, and it has to come after the path is set |
| F342 (qwen3-coder) Import placed after path manipulation | `tests/conftest.py:15` | The import has to come after sys.path.insert, or it couldn't find the project's modules |
| F345 (qwen3-coder) Potential performance issue with repeated imports | `tests/conftest.py:38` | The fixture is session-scoped and runs once; Python also caches imports |
| F346 (qwen3-coder) Inconsistent assertion logic for zero values | `tests/test_cleaning.py:13` | (df[col] == 0).sum() == 0 is a correct way to say 'no zeros left' |
| F258 (deepseek-coder-v2) The test checks for zeros in 'Pct_Expenditure' for rows where 'Year' is 2015, but it in... | `tests/test_cleaning.py:18` | The test checks that no 2015 value is still zero after cleaning, which is exactly BR-1's promise |
| F139 (qwen2.5-coder) The test does not handle the case where the BMI column might be empty after dropping NaNs. | `tests/test_cleaning.py:25` | An empty Series passes between().all() without an error |
| F348 (qwen3-coder) Potential floating point comparison issue | `tests/test_cleaning.py:36` | Both sides are the same recorded values, so isclose is exactly right |
| F259 (deepseek-coder-v2) The test assumes that validate_schema will always return an empty list when the schema... | `tests/test_config.py:6` | An empty list meaning 'compatible' is validate_schema's documented contract (its docstring) |
| F145 (qwen2.5-coder) The assertion does not specify what should happen if no problem contains the target col... | `tests/test_config.py:12` | pytest rewrites asserts to show the values on failure, so nothing fails silently |
| F146 (qwen2.5-coder) The assertion does not specify what should happen if the length of the predictor column... | `tests/test_config.py:15` | pytest rewrites asserts to show the values on failure, so nothing fails silently |
| F147 (qwen2.5-coder) The assertion does not specify what should happen if the target column is in the predic... | `tests/test_config.py:17` | pytest rewrites asserts to show the values on failure, so nothing fails silently |
| F260 (deepseek-coder-v2) Missing analysis scripts in DISASTER_RECOVERY.md | `tests/test_disaster_recovery.py:16` | The test does exactly that: it walks analysis/ and notebooks/ and fails when one is missing from the document |
| F153 (qwen2.5-coder) The assertion does not handle the case where the training and test sets are empty. | `tests/test_evaluation.py:13` | GroupKFold never produces an empty fold for 183 countries |
| F155 (qwen2.5-coder) The assertion does not handle the case where the model's predictions are all the same v... | `tests/test_evaluation.py:23` | A model that predicted one value would score R^2 of 0 and fail, which is the correct outcome |
| F358 (qwen3-coder) Inconsistent data handling between old and new methods | `tests/test_leak_free_clipping.py:12` | Both use the same predictor columns in the same order |
| F360 (qwen3-coder) Potential floating point comparison issue | `tests/test_leak_free_clipping.py:26` | np.clip returns the limit values exactly, so >= and <= are safe |
| F262 (deepseek-coder-v2) Using `np.arange` to create an array is unnecessary for this use case. | `tests/test_leak_free_clipping.py:29` | np.arange is the simplest and fastest way to make that array |
| F364 (qwen3-coder) Potential source of empty strings in markdown text extraction | `tests/test_notebooks.py:30` | An empty markdown cell joins to an empty string, and the heading check then fails correctly |
| F166 (qwen2.5-coder) Repeated file existence check in test. | `tests/test_results_and_docs.py:23` | Each result file is checked once (the test is parametrised by file) |
| F370 (qwen3-coder) String formatting precision may not match actual data | `tests/test_results_and_docs.py:45` | The test formats each number to the same precision the documents print it; that is the point of the check (BR-12) |
| F371 (qwen3-coder) String formatting precision may not match actual data | `tests/test_results_and_docs.py:53` | The test formats each number to the same precision the documents print it; that is the point of the check (BR-12) |
| F372 (qwen3-coder) String formatting precision may not match actual data | `tests/test_results_and_docs.py:54` | The test formats each number to the same precision the documents print it; that is the point of the check (BR-12) |
| F373 (qwen3-coder) String formatting precision may not match actual data | `tests/test_results_and_docs.py:56` | The test formats each number to the same precision the documents print it; that is the point of the check (BR-12) |
| F177 (qwen2.5-coder) Reading the same file multiple times. | `tests/test_results_and_docs.py:70` | Each file is read once in that test |
| F265 (deepseek-coder-v2) Comment style inconsistency | `tests/test_results_and_docs.py:79` | Lines 79-80 are the test's docstring, written like every other docstring in the project |
| F266 (deepseek-coder-v2) Comment style inconsistency | `tests/test_results_and_docs.py:80` | Same: it is a docstring |
| F375 (qwen3-coder) Potential command injection vulnerability | `tests/test_site_build.py:13` | The command is a fixed list (the current Python, -m, a module name) with no shell; nothing can be injected |
| F379 (qwen3-coder) Potential regex injection in link validation | `tests/test_site_build.py:56` | The pattern is a fixed string in the test, not built from page content |
| F193 (qwen2.5-coder) BASE_DIR is defined but not used. | `train_model.py:40` | BASE_DIR is used for every path (lines 41-45) and in main (356, 464) |
| F381 (qwen3-coder) Potential index mismatch in interval tracking | `train_model.py:100` | test_idx indexes the original row order for both y and the interval arrays, so they line up |
| F195 (qwen2.5-coder) KFold is instantiated with shuffle=False, which can lead to biased results if the data... | `train_model.py:120` | The unshuffled KFold is deliberate: it reproduces the old 'cv=5' result to explain it (comment, lines 115-118) |
| F196 (qwen2.5-coder) The code assumes 'Status' column exists without checking. | `train_model.py:130` | Line 130 checks for 'Status' before using it |
| F383 (qwen3-coder) Missing error handling for Status column access | `train_model.py:130` | The column is checked just before it is read |
| F197 (qwen2.5-coder) The code assumes 'Status' column exists without checking. | `train_model.py:242` | There is no Status access at line 242; line 201 checks before use |
| F269 (deepseek-coder-v2) The function `compute_model_showdown` is using GroupKFold for cross-validation, which i... | `train_model.py:287` | GroupKFold does not shuffle; it is deterministic |
| F201 (qwen2.5-coder) Calculating quantiles on the entire target `y` array in each iteration. | `train_model.py:311` | The quantiles are computed once, before the loop (line 311) |
| F202 (qwen2.5-coder) Calculating `n_top` in each iteration. | `train_model.py:312` | n_top is computed once, before the loop (line 312) |
| F387 (qwen3-coder) Repeated model fitting in loop without caching | `train_model.py:320` | Each fold must train its own model; caching would defeat the cross-validation |
| F388 (qwen3-coder) Potential NaN values in correlation calculation | `train_model.py:340` | Every model is scored on the same folds, so every country appears in every model's errors; no NaN |
| F205 (qwen2.5-coder) Fitting the pipeline twice. | `train_model.py:402` | The pipeline is fitted once (line 402); transform() reuses the learned limits, it doesn't refit |
| F390 (qwen3-coder) Hardcoded group column reference | `train_model.py:431` | The group column is confirmed earlier: main raises if cv_report is None (lines 425-429) |
| F207 (qwen2.5-coder) Checking for finite values in each iteration. | `train_model.py:483` | The limits can be infinite when a column has no clipping configured, so the check is needed |
| F208 (qwen2.5-coder) Converting residuals to a list. | `train_model.py:500` | The list is needed: NumPy arrays can't be written to JSON |
| F209 (qwen2.5-coder) Selecting top features based on permutation importance. | `train_model.py:522` | The top features come from the permutation importances just computed; they aren't known beforehand |
| F211 (qwen2.5-coder) Converting grid values and predicted values to lists. | `train_model.py:530` | The lists are needed for JSON |
| F392 (qwen3-coder) No error handling for config loading failure | `tune_hyperparameters.py:58` | load_config already raises a clear ConfigError |
| F214 (qwen2.5-coder) The code does not handle potential errors when loading the configuration file. | `tune_hyperparameters.py:60` | load_config raises ConfigError with a clear message for a missing, empty or incomplete file |
| F215 (qwen2.5-coder) Loading the entire dataset to just get column names is inefficient. | `tune_hyperparameters.py:67` | Only the header row is read (nrows=0, line 61) |
| F270 (deepseek-coder-v2) Potential error in handling previous tuning results | `tune_hyperparameters.py:100` | The file is only opened after os.path.exists (line 94) |
| F395 (qwen3-coder) GridSearchCV instantiated inside function without clear benefit | `tune_hyperparameters.py:120` | GridSearchCV is not created inside rf_pipeline; it is created once, after it (line 120) |
| F396 (qwen3-coder) Redundant model fitting for default parameters | `tune_hyperparameters.py:138` | The default model is fitted once (line 139) |
| F398 (qwen3-coder) Potential KeyError in rank comparison | `tune_hyperparameters.py:162` | The lookup only happens for keys checked with 'in rand' (line 164) |

## Row for Technical-Design.md, section 8 "Code reviews"

Ready to paste. The project fills in the task numbers.

| Date | Reviewer | Scope | Worth doing | Already fine | Wrong | Tasks created |
|---|---|---|---|---|---|---|
| 2026-12-25 | Local-LLM-Lab: qwen2.5-coder:14b, deepseek-coder-v2:16b, qwen3-coder:30b, checked by Claude ([review](code-reviews/2026-12-25-Code-Review.md)) | Commit `2617fa0`, all code except notebooks (41 files, 3,977 lines) | 13 findings = 6 items, plus 2 items found by Claude (8 in all: CR-2026-12-25-1 to -8) | 228 | 158 | to fill in |

## Appendix: how the models did

This measures the reviewers, not the code. It feeds Local-LLM-Lab's model ratings, not this project's task list.

| Model | Findings | Worth doing | Distinct items | Already fine | Wrong | Share worth doing | Time | On the GPU |
|---|---|---|---|---|---|---|---|---|
| qwen2.5-coder:14b | 218 | 4 | 3 | 131 | 83 | 1.8% | 10.8 min | 100% |
| deepseek-coder-v2:16b | 54 | 4 | 4 | 28 | 22 | 7.4% | 2.9 min | 92.4% |
| qwen3-coder:30b | 127 | 5 | 3 | 69 | 53 | 3.9% | 14.3 min | 54.2% |

**How to read it:** "worth doing" counts findings Claude confirmed. "Distinct items" counts the separate problems behind them, because a model sometimes raised the same thing twice. "Share worth doing" is the fraction of a model's findings worth reading.

**What it means:**

- **Most findings aren't worth the owner's time.** About 97 of every 100 were technically true but not worth changing, or simply wrong.
- **Each model found something the others missed.** deepseek-coder-v2 alone found the write guard (CR-1) and the config error (CR-3). qwen2.5-coder alone found the assert (CR-4). qwen3-coder alone found the weak clipping test (CR-5). All three found the duplicate code and the weak outside-resource check.
- **Smallest and fastest was most precise.** deepseek-coder-v2 raised the fewest findings, was the fastest, and had the highest share worth doing.
- **Its findings look formulaic, though.** It returned exactly one finding for almost every part, which suggests a habit rather than a judgment about each file.
- **Two blind spots for every model.**
  - All three treated the fixed-size slide files like web pages, flagging their fixed sizes and inline layout as faults.
  - None noticed the Somalia contradiction or the uncommitted BR-16 work. Those need the saved results and git history, which the models are never shown.
