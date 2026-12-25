# Technical Design: Life Expectancy Predictor

- **Last updated:** 2026-12-24 (BR-16 added the same day)
- **Matches code at:** `2617fa0` (master). Only documents have changed since.
- **Template version:** 1

This is the one place that explains how the code is built. It was checked against the code at the
commit above, not written from memory. The business view is in [Project-Brief.md](Project-Brief.md).
Every step is recorded in [Beginning-End-Development-Guide.md](Beginning-End-Development-Guide.md).

## 1. Overview

The project trains a Random Forest that predicts a country's life expectancy from 13 WHO health
and economic indicators (2,928 country-years, 2000–2015). It also measures honestly how well the
model works for countries it has never seen. It is a **local tool plus a static page**.
- Python scripts run on the owner's PC. They clean the data, train and evaluate the model, run
  the analyses, and save the results as JSON.
- A build script turns those saved results, the notebooks and the presentation into a static
  project page at <https://schirko.com/scott/life-expectancy/>. The schirko.com portfolio site
  serves that page from the shared server.
- Nothing runs on the server for this project. There is no app, API or database, and no live model.

## 2. Architecture

```mermaid
flowchart LR
    csv[(WHO CSV<br/>data/)] --> prep[data_prep.py<br/>clean + fill gaps]
    cfg[config/who_life_expectancy.yaml] --> loader[config_loader.py]
    loader --> prep
    prep --> train[train_model.py<br/>clip + Random Forest<br/>random split, GroupKFold]
    train --> results[(model/*.json<br/>rf_model.joblib<br/>data/clean_data.csv)]
    results --> analysis[analysis/*.py<br/>leak, fairness, band,<br/>shrinkage, outside data]
    ext[(UCDP CSV, EM-DAT xlsx<br/>data/external/)] --> analysis
    analysis --> results
    results --> nb[notebooks/01–08<br/>saved outputs]
    results --> charts[site_build/presentation_charts.py]
    charts --> deck[site_build/export_deck.py<br/>PDF, PPTX, HTML]
    results --> build[site_build/build_site.py]
    nb --> build
    deck --> build
    build --> site[Schirko repo<br/>scott/life-expectancy/]
    site --> live[schirko.com<br/>Coolify deploy]
```

**How to read it:** data and settings on the left flow through the scripts in the middle into
saved results. The page build reads only those saved results, never the raw data.
**What it means:** every number on the page traces back to a file in `model/`, and the tests check
that the documents quote those files correctly.

| Part | What it does | Where it lives in the code | Runs on |
|---|---|---|---|
| Config loader | Reads the YAML, builds a `DatasetConfig`, checks it against the CSV's headers | `config_loader.py` (`load_config`, `validate_schema`) | PC |
| Cleaning | Normalises headers, turns fake values into gaps, fills gaps per country, drops columns | `data_prep.py` (`load_and_clean`, `get_unclipped_df`) | PC |
| Leak-free clipping | Learns outlier limits from training rows only | `data_prep.py` (`FoldWinsorizer`, `fold_winsorizer`) | PC |
| Training and evaluation | Random split, random-fold and country-fold cross-validation, model showdown, diagnostics | `train_model.py` (`rf_pipeline`, `compute_cv_comparison`, `compute_model_showdown`, `main`) | PC |
| Tuning | Searches Random Forest settings on country folds | `tune_hyperparameters.py` | PC |
| Analyses | Leak check, fairness, uncertainty band, shrinkage, outside data | `analysis/*.py` | PC |
| Notebooks | Explain each step with saved outputs | `notebooks/01–08` | PC (PyCharm) |
| Deck | Charts, then PDF, PowerPoint and HTML from the deck source | `site_build/presentation_charts.py`, `site_build/export_deck.py`, `presentation/deck_source/` | PC |
| Page build | Static page, notebook and document pages, charts, fonts | `site_build/build_site.py`, `site_build/site_template.html` | PC; the output is served by schirko.com |
| CI | Runs the tests on every push | `.github/workflows/tests.yml` | GitHub Actions |

## 3. Data model

There is no database. Everything is files in the project folder.

| Table or file | Key fields | Holds personal data? | Where it lives | Backed up by |
|---|---|---|---|---|
| `data/Life_Expectancy_WHO_Data.csv` | Country, Year, Status, Life expectancy, 18 indicators; 2,928 rows | No (country-level statistics) | git | git; SHA-256 in DISASTER_RECOVERY.md section 3 |
| `data/clean_data.csv` | Same keys, cleaned and gap-filled | No | git | Rebuilt by `train_model.py` |
| `data/external/BattleDeaths_v26_1_conf.csv` | UCDP conflict deaths by country-year | No | git (CC BY 4.0) | git; checksum in DISASTER_RECOVERY.md |
| `data/external/emdat_epidemics_2000_2015.xlsx` and `outside_data_by_country_year.csv` | EM-DAT epidemic events, and the joined outside-data table | No | **Local only, git-ignored** (redistribution not allowed) | The owner's local backup; can be downloaded again |
| `model/metadata.json` | Scores, predictors, training clip limits | No | git | Rebuilt by `train_model.py` |
| `model/diagnostics.json` | Cross-validation results, per-country errors, showdown, importance, partial dependence, missingness | No | git | Rebuilt by `train_model.py` |
| `model/{leak_check,fairness_check,interval_calibration,shrinkage_check,outside_data_check,tuning_results}.json` | One result file per analysis | No | git | Rebuilt by its script (order in DISASTER_RECOVERY.md section 5) |
| `model/rf_model.joblib` | The trained forest (200 trees, about 38 MB). It expects **already-clipped** inputs (gap E17). | No | git | Rebuilt by `train_model.py` |
| `notebooks/oof_predictions.csv` | Out-of-fold predictions for notebooks 05–06 | No | git | Rebuilt by notebook 03 |

Backup and rebuild steps: [DISASTER_RECOVERY.md](DISASTER_RECOVERY.md).

## 4. Interfaces

| Interface | Kind | Sign-in needed | Purpose |
|---|---|---|---|
| `python train_model.py [config.yaml]` | Command line | No | Clean, train, evaluate; write `model/` and `data/clean_data.csv` |
| `python tune_hyperparameters.py`, `python -m analysis.<name>` | Command line | No | Tuning and the six analyses; each writes one JSON in `model/` |
| `python -m site_build.presentation_charts`, `python -m site_build.export_deck` | Command line | No | Deck charts and exports in `presentation/` |
| `python -m site_build.build_site` | Command line | No | Writes the page into `SITE_DIR` (from `.env`). It refuses the portfolio root. |
| `.env` → `SITE_DIR` | File read | No | Output folder (a path, not a secret) |
| `https://schirko.com/scott/life-expectancy/` with `notebooks/`, `docs/`, `images/`, `fonts/`, `presentation/` | Static pages | No | Public project page. Every page is `noindex`, has no inputs, and loads nothing from other sites. |
| GitHub repository and Actions | Service | The owner's GitHub account (push) | Code hosting and the test run on each push |
| Outside data services | — | — | None at run time. UCDP and EM-DAT were downloaded by hand once. |

## 5. Business rules

| ID | Rule | Where in code | Test that proves it |
|---|---|---|---|
| BR-1 | A literal 0 in Infant deaths, Under-five deaths or Health expenditure (% GDP) means "not reported", so it becomes a gap. | `data_prep.py:_fix_implicit_nulls`; list in the config `zero_as_null` | `test_cleaning.py::test_zero_means_missing`, `::test_health_expenditure_2015_is_filled_not_zero` |
| BR-2 | A BMI outside 10–50 is impossible, so it becomes a gap. | `data_prep.py:_fix_implicit_nulls`; config `range_as_null` | `test_cleaning.py::test_bmi_outside_plausible_range_becomes_a_gap` |
| BR-3 | Gaps are filled from the country's own trend (linear interpolation over years), then the country's median, then the column median, so no input gaps are left. | `data_prep.py:_interpolate_grouped` | `test_cleaning.py::test_no_gaps_left_in_the_inputs`. The last fallback leaks slightly (E1). |
| BR-4 | Rows with no life-expectancy value are dropped before anything else. | `data_prep.py:load_and_clean` | none yet (E14) |
| BR-5 | Every column the config names must exist in the CSV, and a mismatch stops training with a clear message. | `config_loader.py:validate_schema`; `train_model.py:main` | `test_config.py::test_config_matches_the_csv`, `::test_missing_column_is_reported` |
| BR-6 | The model uses exactly the 13 configured predictors. Thinness 5–9, GDP, Infant deaths, Population and BMI are dropped (collinear or too sparse). | `config/who_life_expectancy.yaml` (`predictors`, `drop_columns`); `data_prep.py:get_unclipped_df` | `test_config.py::test_thirteen_predictors` |
| BR-7 | Outlier clipping limits are learned from training rows only, per column, by scipy's winsorize definition. Clipping is the first step of the pipeline. | `data_prep.py:FoldWinsorizer`; `train_model.py:rf_pipeline` | `test_leak_free_clipping.py` (all four tests) |
| BR-8 | The target (life expectancy) is never clipped. | `data_prep.py:winsorize_df`, `fold_winsorizer` (predictors only) | `test_cleaning.py::test_target_is_never_clipped` |
| BR-9 | The headline score holds whole countries out (GroupKFold, 5 folds), so no country is in both training and test. | `train_model.py:compute_cv_comparison` | `test_evaluation.py::test_no_country_is_in_both_training_and_test`, `::test_small_model_predicts_unseen_countries`; `test_results_and_docs.py::test_scores_are_in_the_expected_range` |
| BR-10 | The uncertainty band is the 10th–90th percentile of the trees' predictions, stretched by a factor per group (developed / developing). The factors are cross-fitted so that about 80% of unseen-country values fall inside. | `train_model.py:compute_cv_comparison` (raw band); `analysis/interval_calibration.py` (`needed_factor`, `stretch`) | Only indirectly: the saved results exist (`test_every_analysis_has_saved_results`). No test checks the coverage or the factor rule. **None yet (E15).** |
| BR-11 | Six countries that the dataset labels "Developing" are treated as Developed in the fairness and band checks (Canada, Finland, France, Greece, Israel, Republic of Korea). | `analysis/fairness_check.py:MISLABELLED_AS_DEVELOPING`, used by `interval_calibration.py` | Only indirectly: `test_documentation_tables_match_results` checks the corrected Developed row. **None yet (E16).** |
| BR-12 | Every number quoted in the README, FINDINGS and DOCUMENTATION comes from the saved results. | The documents; `model/*.json` | `test_results_and_docs.py` (headline, findings and table tests) |
| BR-13 | Data whose licence forbids redistribution (EM-DAT) is never tracked in git. | `.gitignore` | `test_disaster_recovery.py::test_redistribution_restricted_data_is_not_tracked` |
| BR-14 | The page build writes only its own folder. Every page is `noindex`, no page loads a script, font or stylesheet from another site, and links between documents never break. | `site_build/build_site.py` (`SITE_DIR` guard, `strip_notebook_scripts`, `_doc_link`) | `test_site_build.py::test_refuses_to_write_the_portfolio_root`, `::test_builds_all_pages_with_back_bar_and_noindex` |
| BR-15 | The presentation appears on the page only from an export of this deck (first slide checked), and the newest export of each type wins. | `site_build/build_site.py` (`_first_slide_text`, `_presentation_source`, `presentation_html`) | `test_site_build.py::test_presentation_section_only_when_exported`, `::test_deck_source_builds_every_slide` |

| BR-16 | The line under the page title and the Milestones table are read from `docs/Site-Milestones.md` at every build: "All N milestones done · last: …" when every row is Done, otherwise "Milestone k of N · name" for the first row not done. | `site_build/build_site.py` (`read_milestones`, `milestone_line`, `milestones_table`) | `test_site_build.py::test_milestone_line_and_table_come_from_the_milestones_file`, `::test_builds_all_pages_with_back_bar_and_noindex` |

16 rules; 3 have no direct test yet (E14, E15, E16).

## 6. Key design decisions

The reasons are written out once, in the Decisions table of the Development Guide. The plain-language
lessons are in [Learning-Guide.md, "What was learned"](Learning-Guide.md#what-was-learned).

| Decision | Alternatives considered | Why | Learning Guide |
|---|---|---|---|
| All dataset knowledge in one YAML config | Hard-coded columns in the scripts | Another WHO-style CSV can be used without code changes | [What was built](Learning-Guide.md#what-was-built-in-one-page) |
| Country-held-out score (GroupKFold) is the headline | A random split only | A random split leaks a country's other years | [What was learned](Learning-Guide.md#what-was-learned): "The test matters more than the model" |
| Clipping inside each training split (`FoldWinsorizer`) | Clipping all rows first | Removes a leak; measured four ways | "Leaks hide in cleaning" |
| Random Forest kept | Gradient Boosting, Hist Gradient Boosting, Linear Regression | All tree models tie on unseen countries; the data is the limit | "The test matters more than the model" |
| Results saved as JSON, and the page built from them | Typing numbers into the page | The tests can check that documents match results | Rules 8 and 3 in [Rules for working on this project](Learning-Guide.md#rules-for-working-on-this-project) |
| Static page, no app | Streamlit on the server | Nothing to run or secure on the server | [What was built](Learning-Guide.md#what-was-built-in-one-page) |
| Self-hosted fonts and no notebook scripts | Google Fonts, CDN scripts | No outside requests; works under a strict CSP | Rule 3 |

## 7. Quality

- **Tests:** 46 pytest tests in `tests/`, checking:
  - cleaning;
  - config;
  - leak-free clipping;
  - evaluation;
  - that the results match the documents;
  - the notebooks;
  - the page build;
  - disaster recovery.

  Run them with `python -m pytest -q`. At `2617fa0`, Claude's workspace (a fresh clone, Linux,
  Python 3.13.18) gives **45 passed, 1 skipped** in about 14 s. The skipped
  test needs the local-only EM-DAT table. On the owner's PC all 46 pass (last full run reported
  at milestone 26). GitHub Actions runs the suite on every push.
- **Performance and limits:**
  - `python train_model.py` took **37 s** in Claude's workspace (2 CPU cores) on 2026-12-24. It
    reproduced the saved scores: random-split R² 0.9603, country-fold R² 0.901.
  - The saved forest is about 38 MB.
  - The data covers 183 countries over 2000–2015. The model is not meant for years outside that
    range or for sub-national data.
- **Security:** see [Security.md](Security.md) (checklist version 3).
- **Local models used:** none. The model is a scikit-learn Random Forest trained here. Claude was
  used as a development tool only.

## 8. Known gaps and code review log

### Known gaps

- **Fallback-median leak.** The last-resort gap filler uses medians from all rows, so held-out
  countries can influence it slightly (E1).
- **Deck viewer script.** The web copy of the presentation viewer keeps one inline script (E2).
- **Untested rules.** Three business rules have no direct test: BR-4 (E14), BR-10 (E15) and BR-11 (E16).
- **Saved forest needs clipped inputs.** `model/rf_model.joblib` is the forest alone and expects
  inputs that are already clipped. Anyone loading it must clip first, using `clip_limits_train`
  in `metadata.json`. Saving the whole pipeline would remove that trap (E17).
- **Dependency advisory.** One advisory in a dependency has no fix released yet. It is re-checked
  monthly (E4).

### Code reviews

The local-model code audit from Local-LLM-Lab will be recorded here. This project is its pilot.

| Date | Reviewer | Scope | Worth doing | Already fine | Wrong | Tasks created |
|---|---|---|---|---|---|---|
