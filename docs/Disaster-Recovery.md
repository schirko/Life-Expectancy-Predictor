# Disaster Recovery: Rebuilding the Life Expectancy Predictor From Scratch

**Last reviewed at milestone: 27** (2026-12-22)

This document is everything needed to recreate the whole project, its results, its
project page, its presentation and its documentation, starting from nothing but a
Windows PC, the owner's local backups and the accounts noted below. It is written so it
can be followed step by step without knowing the project.

**Keeping it current.** Every milestone that adds a script, a notebook, a data source,
a dependency or an output updates this document in the same change, and bumps the
"Last reviewed at milestone" line above. `tests/test_disaster_recovery.py` fails if
any analysis script or notebook is not named here, if the milestone number above falls
behind the build log in `docs/DOCUMENTATION.md`, or if the committed source data no
longer matches the checksums below.

**Out of scope.** The hosting and services that the whole portfolio shares are
documented elsewhere and are not repeated here: the VPS at OVHcloud, Coolify (which
deploys the portfolio site from GitHub), Neon, and GitHub itself. They are recovered once,
for every site, in [Shared-Infrastructure-Recovery.md](file:///B:/Development/Python/IntelliDec-Desk/docs/Shared-Infrastructure-Recovery.md)
(`B:\Development\Python\IntelliDec-Desk\docs\Shared-Infrastructure-Recovery.md`); the
schirko.com site's own part is in the Schirko project's Disaster-Recovery document. This document covers
everything from "I have a PC and my backups" up to "the project page files are in the
portfolio repository, ready to deploy".

---

## 1. What exists, and where it lives

| Thing | Lives in | If it is lost |
|---|---|---|
| Code, config, tests, notebooks (with outputs), docs | Git repo `schirko/Life-Expectancy-Predictor`, plus the owner's local backups | Restore from either |
| WHO source data `data/Life_Expectancy_WHO_Data.csv` | Git repo | Restore from git; originally the Kaggle dataset "Life Expectancy (WHO)" (kumarajarshi). Checksum in section 3 |
| UCDP conflict data `data/external/BattleDeaths_v26_1_conf.csv` | Git repo (licence CC BY 4.0 allows it) | Restore from git, or re-download (section 3) |
| **EM-DAT epidemic data** `data/external/emdat_epidemics_2000_2015.xlsx` | **Local only** (not in git: EM-DAT's terms forbid redistributing it) | Local backup, or re-download with a free account (section 3) |
| Joined outside data `data/external/outside_data_by_country_year.csv` | **Local only** (derived from EM-DAT) | Regenerate: `python -m analysis.external_data` |
| Trained model and all results `model/*.json`, `model/rf_model.joblib`, `data/clean_data.csv`, `notebooks/oof_predictions.csv` | Git repo | Regenerate (section 5); expected numbers listed |
| `.env` (where the page build writes) | **Local only** | Recreate from `.env.example` (section 4) |
| `venv/` | **Local only** | Recreate (section 4) |
| `notes/` (the owner's .docx notes) | **Local only**, by choice | Local backup only |
| Project page files | Portfolio repo `Schirko`, folder `scott/life-expectancy/` | Rebuild with `python -m site_build.build_site` (section 7) |
| Presentation (Claude Slides deck) | Claude artifact; **source copy** in `presentation/deck_source/`; charts in `docs/presentation_charts/` | Rebuild the deck from the source (section 8) |
| Presentation exports (PDF, PowerPoint, HTML) | `presentation/` in this repo and the portfolio repo | Re-export from the deck (section 8) |
| Living project documentation (Claude Doc) | Claude artifact | `docs/DOCUMENTATION.md` is the full in-repo copy; recreate from it (section 9) |
| Portfolio-owned files this page depends on | Schirko repo: `scott/backbar.css`, `scott/index.html` (the card), `scott/styles.css`, the favicons | Owned and recovered by the portfolio project; this project never writes them |
| GitHub Actions test workflow `.github/workflows/tests.yml` | Git repo | Restore from git |

---

## 2. Prerequisites

- Windows PC with **Python 3.14** (the working venv is 3.14.7; the CI tests run on
  3.12, so 3.12 or later works). From python.org, "Add to PATH" ticked.
- **Git**, signed in to GitHub (for pushing).
- **PyCharm** (to run the notebooks; any Jupyter works).
- Folder layout: projects live under `B:\Development\Python\`. This project is
  `B:\Development\Python\Life-Expectancy-Predictor` and the portfolio is
  `B:\Development\Python\Schirko`. Other paths work if `.env` is changed to match.

---

## 3. Source data

| File | In git? | Where it came from | Checksum (SHA-256, line endings as LF) |
|---|---|---|---|
| `data/Life_Expectancy_WHO_Data.csv` | Yes | Kaggle, "Life Expectancy (WHO)" by kumarajarshi, from WHO Global Health Observatory and UN data, 2000–2015 | `ea85d308f00dd6c6a4eff323f8a0ea0df20153864277cb65c8e91725788c49e4` |
| `data/external/BattleDeaths_v26_1_conf.csv` | Yes | UCDP Battle-Related Deaths Dataset, **version 26.1**, **conflict level**, CSV, from https://ucdp.uu.se/downloads/ (unzip `ucdp-brd-conf-261-csv.zip`) | `e6f771cf1a5e47779979aad11c6f6b8ede83c52f6751f85282fbf90fe50e1ef5` |
| `data/external/emdat_epidemics_2000_2015.xlsx` | **No** | EM-DAT, https://public.emdat.be/ (free account). Data → Classification: **Natural → Biological → Epidemic** (or leave blank and download everything; the script filters to epidemics), Countries: all, From **2000** To **2015**, historical events off → Download. Save as this exact name | (Excel files change on every download; no checksum) |

Git may convert line endings on Windows; the checksums above are taken with LF line
endings, which is how `tests/test_disaster_recovery.py` checks them.

**Citations required by the sources** (also in `docs/DOCUMENTATION.md`):

- UCDP: UCDP Battle-Related Deaths Dataset, version 26.1, Uppsala Conflict Data Program, plus the journal article the UCDP download page names for that version. UCDP data are released under CC BY 4.0 (free to share with attribution).
- EM-DAT: EM-DAT, CRED / UCLouvain, Brussels, Belgium – www.emdat.be (custom request 2026-11-24). Non-commercial use; the raw data may not be redistributed.

---

## 4. Environment

From PowerShell:

```powershell
cd B:\Development\Python
git clone https://github.com/schirko/Life-Expectancy-Predictor.git
cd Life-Expectancy-Predictor
python -m venv venv
venv\Scripts\Activate.ps1
pip install -r requirements-lock.txt
Copy-Item .env.example .env
```

- `requirements-lock.txt` pins every package to the exact version of the working setup.
  If a pinned version will not install on a newer Python, fall back to the loose lists:
  `pip install -r requirements.txt -r requirements-dev.txt ipykernel`.
- Edit `.env` so `SITE_DIR` points at the portfolio's folder for this project:
  `SITE_DIR=B:\Development\Python\Schirko\scott\life-expectancy`
- Put the EM-DAT file in `data\external\` (from backup or re-downloaded, section 3).
- In PyCharm: open the folder, Settings → Project → Python Interpreter → *Add* →
  *Existing* → `venv\Scripts\python.exe`.

---

## 5. Regenerate the results (in this order)

Every command runs from the project folder with the venv active. Times are rough, on
the owner's PC.

```powershell
python train_model.py                    # ~2 min: cleans, trains, cross-validates, diagnostics
python tune_hyperparameters.py           # ~3 min: 36-setting grid search
python -m analysis.leak_check
python -m analysis.fairness_check
python -m analysis.interval_calibration
python -m analysis.shrinkage_check
python -m analysis.external_data         # needs the EM-DAT file
python -m analysis.outside_data_check    # ~2 min
python -m site_build.presentation_charts # the deck's charts
python -m site_build.export_deck         # the presentation's PDF, PowerPoint and HTML
```

**What each writes:**

| Command | Writes |
|---|---|
| `train_model.py` | `model/rf_model.joblib`, `model/metadata.json`, `model/diagnostics.json`, `data/clean_data.csv` |
| `tune_hyperparameters.py` | `model/tuning_results.json` |
| `analysis.leak_check` | `model/leak_check.json` |
| `analysis.fairness_check` | `model/fairness_check.json` |
| `analysis.interval_calibration` | `model/interval_calibration.json` |
| `analysis.shrinkage_check` | `model/shrinkage_check.json` |
| `analysis.external_data` | `data/external/outside_data_by_country_year.csv` |
| `analysis.outside_data_check` | `model/outside_data_check.json` |
| `site_build.presentation_charts` | `docs/presentation_charts/*.png` |

**Expected headline numbers** (the owner's machine; another machine may differ in the last
digit because of how ties are ordered):

| Result | Expected |
|---|---|
| R², random 20% held out | 0.960 |
| Average miss, random split | 1.15 years |
| R², unseen countries (5 folds) | 0.901 |
| Average miss, unseen countries | 2.14 years |
| Developed vs developing gap | 0.41 years |
| Outside data: change in miss with conflict / epidemic / reporting | −0.001 / −0.004 / +0.056 years |

---

## 6. Tests and notebooks

```powershell
python -m pytest -q
```

All tests should pass (46 at milestone 26, more after). Two tests need the local-only
outside-data table and are skipped on a clean clone until `analysis.external_data` has
been run.

**Notebooks** (`notebooks/`), run in PyCharm with the venv as the kernel, each with
*Run All*:

| Notebook | Notes |
|---|---|
| `01_the_data.ipynb` | |
| `02_cleaning_and_the_leak.ipynb` | |
| `03_the_model_and_the_honest_test.ipynb` | Run before 05 and 06: writes `notebooks/oof_predictions.csv` |
| `04_what_drives_the_predictions.ipynb` | |
| `05_where_the_model_fails.ipynb` | |
| `06_fairness_and_the_uncertainty_band.ipynb` | |
| `07_what_did_not_help.ipynb` | |
| `08_outside_data.ipynb` | Needs the outside-data table (section 5) |
| `Life_Expectancy_Claude.ipynb` | The original practicum notebook; history only, no need to re-run |

The committed notebooks already contain their outputs, and the page build exports
those outputs without re-running anything, so re-running them is only needed after the
results change.

---

## 7. The project page

The page is static HTML that this project generates into the portfolio repository.

```powershell
python -m site_build.build_site
```

- Reads `.env`, writes `index.html`, `notebooks/`, `docs/`, `images/`, `fonts/` (copied
  from `site_build/fonts/`) and `presentation/` into `SITE_DIR` (the portfolio's `scott/life-expectancy/`).
- Refuses to run if `SITE_DIR` points at the portfolio root (`scott/`), so it can never
  overwrite the portfolio's own `index.html` or `styles.css`.
- Ends with `Site written to ... (N pages, back bar and favicons verified)`.

Then publish through the portfolio repo:

```powershell
cd B:\Development\Python\Schirko
git add scott/life-expectancy
git commit -m "Life expectancy: rebuild"
git push
```

Deployment from GitHub to the VPS is the portfolio's (Coolify; see
`B:\Development\Python\IntelliDec-Desk\docs\Shared-Infrastructure-Recovery.md`).

**Ownership rules that must survive a rebuild** (also in `docs/DOCUMENTATION.md`,
"Publishing Rules"): this project writes only `scott/life-expectancy/` and its card
screenshot `scott/images/screenshots/life-expectancy.png`. The portfolio project owns
`scott/index.html`, `scott/styles.css` and `scott/backbar.css`; the card text for this
project is handed to the owner to pass on. Every page is `noindex`.

**The card screenshot**: open the live page at 1440×810 with the back bar hidden and
save it as `scott/images/screenshots/life-expectancy.png` (Claude can do this).

---

## 8. Presentation

**Quickest, with or without the Claude deck:**

```powershell
python -m playwright install chromium   # once per machine
python -m site_build.export_deck
python -m site_build.build_site
```

`export_deck` draws the slides from `presentation/deck_source/` (fonts bundled in
`deck_source/fonts/`) and writes the PDF, PowerPoint (slide pictures with titles and
speaker notes) and HTML into `presentation\`.

**Or, if the Claude Slides deck still exists:** open it, Share → Export → PDF, PowerPoint,
HTML, save the three files into `presentation\` (this PowerPoint has editable text),
then run the page build. The build
picks the newest file of each type whose first slide reads "Can you predict how long
people live", makes the slide images and cover from the PDF, and publishes them.

**If the deck is lost**, rebuild it from `presentation/deck_source/`:

1. In Claude, ask for a new Slides deck built from the files in
   `presentation/deck_source/` of this repository (give it the folder or attach the
   files), with the same title.
2. Upload the nine charts in `docs/presentation_charts/` to the new deck, and replace
   each `/_blob/...` address in the slide files with the new one; `BLOB_MAP.json` says
   which address is which chart.
3. Check the slide count (17 at milestone 25) and the speaker notes, then export as above.
4. Copy the new deck's files back into `presentation/deck_source/` (the addresses will
   have changed) and update `BLOB_MAP.json`.

**Keeping the source current:** any change to the deck is copied into
`presentation/deck_source/` in the same session, before exporting.

---

## 9. Documentation

- `docs/DOCUMENTATION.md` is the full record: method, every diagnostic, decisions, and
  the build log (one row per milestone). It is the authoritative copy.
- `docs/FINDINGS.md` is the plain-English summary of every finding.
- The **Claude Doc** ("Life Expectancy Predictor: Project Documentation") mirrors
  `DOCUMENTATION.md` and the Findings in two tabs. If it is lost, ask Claude to create a
  new doc from `docs/DOCUMENTATION.md` and `docs/FINDINGS.md`.
- This file, `docs/Disaster-Recovery.md`.
- The IntelliDec standard documents (added 2026-12-22), all in `docs/`:
  - Project-Brief.md
  - Beginning-End-Development-Guide.md
  - Site-Milestones.md
  - Enhancements-and-Bugs.md
  - Security.md
  - Fallback-Guide.md
  - Training-Guide.md
  - Learning-Guide.md
  - Technical-Design.md (added 2026-12-24)
  - code-reviews/ (saved code reviews; the first on 2026-12-25)
  - credits.csv

  All of them are in git; restore them from the repository.

---

## 10. Final check

A rebuild is complete when:

- [ ] `python -m pytest -q` passes.
- [ ] The headline numbers in section 5 match.
- [ ] `python -m site_build.build_site` ends with "back bar and favicons verified" and
      reports the presentation's slide count with no "skipped" lines.
- [ ] The live page shows the numbers from section 5, eight notebooks plus the
      original, and the presentation with all four downloads.
- [ ] The PowerPoint download's first slide reads "Can you predict how long people live?"

---

## 11. Emergency plan

This project runs nothing on a server. It only builds files that the schirko.com portfolio site
serves. Server, DNS and Coolify emergencies are handled by that project and the shared server
document, `B:\Development\Python\IntelliDec-Desk\docs\Shared-Infrastructure-Recovery.md`.

| What happens | What to do |
|---|---|
| The project page is down | Check whether the rest of schirko.com is down. If it is, the problem is the host's (see the shared server document). If only this page is missing, rebuild it (section 7) and push the Schirko repository. |
| The page is defaced or shows something unexpected | Rebuild from git (section 7) and push. Coolify redeploys from git, which replaces whatever was changed. Then check who has push access to the Schirko repository. |
| A secret leaks | The project has none (see `docs/Security.md`). If one is ever added and leaks: rotate it at the service first, then remove it from the files. |
| A data owner complains (EM-DAT, UCDP) | Take the file out of the repository at once and reply to them. Purging git history is an owner decision (Enhancements-and-Bugs E6). |
| Spam or bot traffic | Not this project's: the page has no forms. The host handles traffic. |

**Contacts:** the hosting, registrar and GitHub contacts are in the shared server document.
The data owners are CRED (EM-DAT, UCLouvain) and UCDP (Uppsala University).

---

## 12. Restore tests

Every file and all the data can be rebuilt or downloaded again, so a restore test is a
rebuild: a fresh clone, a new environment, and the tests passing.

| Date | What was restored | Result |
|---|---|---|
| 2026-12-19 | Fresh clone in Claude's workspace, new environment, full test suite | 45 passed, 1 skipped (the local-only EM-DAT table, as expected) |
| 2026-12-19 | The owner's PC, full suite with the local EM-DAT file | 46 passed |
| 2026-12-22 | Fresh clone in Claude's workspace, after the security and documents changes; page built and opened in a headless browser | 45 passed, 1 skipped; page and notebooks render with 0 outside requests |

Aim for one a quarter (Training-Guide.md, Upkeep).

---

## Change history of this document

| Date | Milestone | Change |
|---|---|---|
| 2027-01-01 | 27 | Renamed from `DISASTER_RECOVERY.md` to the standard's name, `Disaster-Recovery.md` (IntelliDec Desk's letter of 2027-01-01), with `git mv` so its history follows; every link and the test updated. No settings, addresses or services changed |
| 2026-12-23 | 27 | Instructions v15: out-of-scope note now links to Shared-Infrastructure-Recovery.md; no settings, addresses or services changed |
| 2026-12-22 | 27 | Page fonts now self-hosted from `site_build/fonts/` (no Google Fonts); notebook pages carry no outside scripts; emergency plan (section 11) and restore tests (section 12) added; the new standard documents listed in section 9; the owner referred to by role |
| 2026-12-19 | 26 | `site_build/export_deck.py` makes the presentation exports from the deck source; fonts bundled; build removes stale presentation files |
| 2026-11-28 | 26 | First version: full rebuild path, data provenance and checksums, exact package versions, deck source in the repo, EM-DAT moved out of git |
