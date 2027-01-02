# Beginning-to-End Development Guide — Life Expectancy Predictor

*Written 2026-12-22 under the IntelliDec Project Documents Standard (version 11, section 3.3).*

**Where the record is.** The project's main record already exists as
[DOCUMENTATION.md](DOCUMENTATION.md). It holds the method, every diagnostic and milestone section,
and the **Build Log** (one row per milestone: What, Why, How it was checked). Under the standard's
rule 4 it keeps its name. This file adds the sections the standard asks for: Overview, Tech stack,
Decisions and Change log. Its Steps section links to the existing record rather than copying it.

## Overview

The project predicts a country's life expectancy from WHO health and economic indicators
(2000–2015) with a Random Forest, then tests honestly how well that works for countries the
model has never seen.

| What | Where |
|---|---|
| Project folder | `B:\Development\Python\Life-Expectancy-Predictor` |
| GitHub repository | <https://github.com/schirko/Life-Expectancy-Predictor> (public, branch `master`) |
| Live page | <https://schirko.com/scott/life-expectancy/>, generated into the portfolio repository `B:\Development\Python\Schirko`, folder `scott/life-expectancy/` |
| Findings (plain English) | [FINDINGS.md](FINDINGS.md) |

**The other documents:**
- [Project-Brief.md](Project-Brief.md): why, scope and goals.
- [Site-Milestones.md](Site-Milestones.md): status.
- [Enhancements-and-Bugs.md](Enhancements-and-Bugs.md): the task list.
- [Security.md](Security.md)
- [Technical-Design.md](Technical-Design.md): how the code is built, business rules and their tests.
- [Learning-Guide.md](Learning-Guide.md): understanding the project, and the rules for working on it.
- [Training-Guide.md](Training-Guide.md): running it day to day.
- [Fallback-Guide.md](Fallback-Guide.md): a new PC.
- [Disaster-Recovery.md](Disaster-Recovery.md): rebuilding everything.
- [credits.csv](credits.csv): outside assets.
- `presentation/README.md`: the deck.

## Tech stack and outside services

| Part | What | Version / limits |
|---|---|---|
| Language | Python | 3.14.7 on the owner's PC; CI on 3.12 |
| Model and data | scikit-learn (Random Forest, GroupKFold), pandas, numpy, scipy, joblib, pyyaml | Exact versions in `requirements-lock.txt` |
| Page build | matplotlib (charts), nbconvert (notebooks), mistune (documents), PyMuPDF (slide images) | `site_build/requirements-site.txt` |
| Presentation | Playwright (Chromium) and python-pptx, for `site_build/export_deck.py` | `requirements-dev.txt` |
| Tests | pytest; GitHub Actions runs them on every push | `.github/workflows/tests.yml` |
| Coding baseline | pre-commit runs Ruff, gitleaks and the notebook check on every commit and the tests on every push (IntelliDec Coding-Baseline.md, standard 3.20) | `.pre-commit-config.yaml`, `pyproject.toml`, `baseline/`, `requirements-dev.txt` (ruff 0.17.8, pre-commit 4.7.0, pip-audit 2.10.1; gitleaks 8.30.1 installed on the owner's PC) |
| Fonts | Inter and Space Grotesk on the page; Libre Baskerville and Public Sans in the deck. All are self-hosted, under the SIL Open Font License. | [credits.csv](credits.csv) |
| Hosting | Static files served by the schirko.com portfolio site (Coolify on the company VPS, deployed from the Schirko repository) | Owned by that project |
| Outside data | WHO "Life Expectancy" (Kaggle); UCDP Battle-Related Deaths v26.1 (CC BY 4.0); EM-DAT epidemics (local only) | Downloaded by hand once; no API, no keys |
| Outside services and keys | None at run time. No API keys exist. | — |
| Local AI models | None. Claude was used as a development tool only. | — |

### Data sources

Standard 3.3 (Docs standard 12, moved into this section and given the standard's columns on 2026-12-28).
Checksums are in [Disaster-Recovery.md](Disaster-Recovery.md) section 3.

| Dataset | Source (link) | Terms or licence | Downloaded | Used for |
|---|---|---|---|---|
| WHO "Life Expectancy" (`data/Life_Expectancy_WHO_Data.csv`), 2,928 country-years, 2000–2015 | [Kaggle: Life Expectancy (WHO)](https://www.kaggle.com/datasets/kumarajarshi/life-expectancy-who) | Public Kaggle dataset of WHO and UN figures | Not recorded (before milestone 4) | All training, testing and results |
| UCDP Battle-Related Deaths v26.1 (`data/external/BattleDeaths_v26_1_conf.csv`) | [UCDP downloads](https://ucdp.uu.se/downloads/) | CC BY 4.0, credited on the page and in FINDINGS | 2026-11-24 (milestone 25) | Outside-data test (milestone 25) and the heavy-conflict count on the page |
| EM-DAT epidemics (`data/external/emdat_epidemics_2000_2015.xlsx`), CRED / UCLouvain | [EM-DAT](https://www.emdat.be/) | Free account; redistribution not allowed, so kept local and git-ignored | 2026-11-24 (milestone 25) | Outside-data test (milestone 25) only |

## Decisions

Decisions before 2026-12-22 are recorded after the fact. "Not recorded" means the reasoning wasn't
written down at the time.

| Date | Decision | Options considered | Why | Revisit if |
|---|---|---|---|---|
| — | Config-driven pipeline: dataset knowledge lives in `config/who_life_expectancy.yaml` (milestone 4) | Not recorded | A second dataset can be swapped in without rewriting code | A dataset needs logic that YAML can't express |
| — | Report the unseen-country score (GroupKFold by country) as the honest number (milestone 8) | Random split only; both | A random split leaks a country's other years into training | Never, for this data |
| — | Keep the Random Forest after the Model Showdown (milestone 12) | Gradient Boosting, Hist Gradient Boosting, Linear Regression | All tree models scored about the same on unseen countries, so the data, not the algorithm, limits accuracy | A new data source changes the ranking |
| — | Learn clipping limits inside each split (FoldWinsorizer) and stop clipping the target (milestone 16) | Clip on all rows (the old way) | Removes a leak; measured four ways | — |
| — | Treat 0% health spending as missing (milestone 21) | Keep zeros | 606 rows of zeros are "not reported", not zero | WHO publishes corrected figures |
| 2026-11-15 | Remove Streamlit; publish a static page (milestone 17) | Keep the app on the VPS | An app nobody needs is code to maintain; every portfolio project is a static page under schirko.com/scott | An interactive feature becomes the point of the project |
| 2026-11-16 | This project writes only its own folder in the portfolio | Edit the card directly | One owner per file avoids clashes between projects | — |
| — | Reject the outside-data step (milestone 25) | Keep conflict, epidemic or reporting-quality inputs | None of them improved unseen-country accuracy, and the reporting signals made it worse | Better-matched outside data appears |
| 2026-11-28 | EM-DAT data kept off git (milestone 26) | Keep it committed | EM-DAT's terms forbid redistribution | — |
| 2026-12-19 | Make the presentation exports from the deck source with `export_deck.py` | Export by hand from Claude Slides | Claude's pages can't be operated by the browser tools, and the build is repeatable | — |
| 2026-12-24 | Publish the page as “The 0.96 That Wasn’t: Stress-Testing a Life Expectancy Model”; the project, repository and folder keep the name Life Expectancy Predictor | “Not Your Average Life Expectancy Predictor”; “Life Expectancy, Honestly”; “Beyond the Classroom Model” | “Life Expectancy Predictor” is a common first project; the new title leads with what sets this one apart (the flattering score taken apart) and keeps “life expectancy” for scanning. The number in the page title comes from the results, not typed. | The random-split score changes |
| 2026-12-23 | Keep the owner's name on the project page and deck | Replace it with "IntelliDec LLC" | Instructions v15 name schirko.com/scott as the employer portfolio, where the owner may be named | The page moves off the employer portfolio |
| 2026-12-22 | Self-host the fonts and strip the notebook export's scripts | Keep Google Fonts and the CDN scripts; add integrity hashes | Nothing loads from another site, visitors' addresses aren't sent to Google, and the pages work under a strict security policy. The notebooks have no equations, diagrams or widgets, so the scripts did nothing. | A notebook needs equations: render them to images instead |
| — | Save every result as JSON in `model/` and build the page, notebooks and deck from those files | Type numbers into the page and documents | Tests can check that every published number matches the results (BR-12); a retrain updates everything | A number is typed by hand (E24 finds the last ones) |
| 2026-12-28 | Notebooks left out of Ruff (lint and format) | Format them with the code | Their saved outputs are published as they ran; reformatting would make the shown code differ from the code that produced the outputs. The commit-time notebook check and the monthly re-run cover them instead | A notebook is rewritten anyway |
| 2026-12-28 | The deck rounds the test count ("More than 50") while the page, README and documentation give the exact count | Pin the exact count on the slide too | The page fills its count automatically; the deck is hand-built, so an exact count forced a re-export for every new test | The deck becomes generated from results |
| 2026-12-24 | Read the milestone line and Milestones section from `Site-Milestones.md` at every build | Type them into the page | The file the Desk reads is the one source; the page can't drift from it (BR-16) | — |
| 2026-12-22 | Keep `DOCUMENTATION.md` as the main record and add this guide beside it | Rename it to this file's name | The standard's rule 4 says don't rename; the published page and links use the old name | — |

## Steps

Every step from the start, with what was built, why and how it was checked, is in
[DOCUMENTATION.md](DOCUMENTATION.md):
- the **Build Log: What, Why and How** table (milestones 1–26);
- the milestone sections before it ("Outlier Clipping Leak Check (Milestone 16)" through
  "Disaster Recovery (Milestone 26)").

Steps from 2026-12-22 on are recorded below and in the change log.

### Step 27: Security checklist v3 and docs standard v11 (2026-12-22)

**What.**
1. **Security checklist.** The IntelliDec security checklist (version 3) was worked through for
   this project, and every row was filled in [Security.md](Security.md). The result:
   - 12 Done;
   - 2 Partly (E2, E3);
   - 0 Not yet;
   - 20 Doesn't apply;
   - 19 Shared (mostly the schirko.com site, which serves the pages).

   That is 53 items in all.
2. **Fixed during the review.**
   - The page loaded Google Fonts. Each notebook page loaded require.js and MathJax from a CDN
     without integrity checks, plus inline settings and a Mermaid loader.
   - The fonts are now served from the page's own `fonts/` folder. The build removes the
     notebook export's scripts (`strip_notebook_scripts` in `build_site.py`).
   - Links from the published documents to documents that aren't published now go to GitHub
     instead of to missing pages.
3. **Docs standard.** The Project Documents Standard (version 11) was adopted. New files:
   - Project-Brief
   - this guide
   - Site-Milestones
   - Enhancements-and-Bugs
   - Security
   - Fallback-Guide
   - Training-Guide
   - Learning-Guide
   - credits.csv

   Disaster-Recovery.md gained "Emergency plan" and "Restore tests" sections. The owner's name was
   replaced with "the owner" in every document, the README and code comments (rule 13). The
   "Still open" items moved to Enhancements-and-Bugs.

**Why.** IntelliDec Desk asked every project to record its security checks and documents in one
shared format. The checklist found a real gap: outside scripts with no integrity checks, and fonts
that sent visitors' addresses to Google. It was cheaper to fix than to record.

**How it was checked.**
- `python -m pytest`: 45 passed and 1 skipped in Claude's workspace (the skip is the local-only
  EM-DAT table). The owner runs the full suite on the PC before pushing.
- The site-build test now asserts:
  - no outside `<script>` or `<link>`;
  - no Google Fonts;
  - no scripts in the notebook pages;
  - the fonts are present;
  - every relative link between documents points to a page that exists.
- The built page and a notebook page were opened in a headless browser with the portfolio's
  `backbar.css`: 0 outside requests, the fonts loaded, and the screenshots looked as before.
- History secret scan: 40 commits, no matches.
- `pip-audit` on the lock file: one advisory with no fix released, in a function the project
  never calls (E4).

### Step 28: Instructions v18 and docs standard 15 (2027-01-01)

**What.** The owner moved the Claude project to the shared instructions version 18, which come with
docs standard 15 and Technical-Design template 5. Before the swap, the project listed its own rules
the new text doesn't cover (they stay in the Learning Guide's "Rules for working on this project"),
its feedback, and its gaps against the standard. Then, on the owner's go-ahead:
- Site-Milestones: Docs standard 15 (partial, see E26), Instructions 18.
- Learning Guide: rule 13 now follows v18 (use helpers when they help, say what each does, check the
  graphics card before a long run) instead of "ask first"; rule 10 says the portfolio may show the
  owner's name and photo, never his personal email.
- Training Guide: the monthly routine audits `requirements-dev.txt` as well as the lock file.
- Technical-Design: template version 5 (the only change to its headings is that section 6 may point to
  a project's own decision log; this project keeps the Development Guide's Decisions table).
- E26 retargeted: the notebooks' first cell prints a label from `.env`, never the computer's name.
  It stays open until the owner re-runs the notebooks, so standard 15 is recorded as partial.
- Five "Desk:" items filed (E28–E32).

**Why.** The Desk measures every project against the same instructions and standard; recording the
versions lets it show this project is current. The first pip-audit of `requirements-dev.txt` was also
the first time a new advisory showed up since 2026-12-22, which is exactly what the monthly routine is for.

**How it was checked.**
- `python -m pytest`: 56 passed and 1 skipped in Claude's workspace (57 collected; the skip is the
  local-only EM-DAT table).
- `pip-audit` on `requirements-lock.txt` and `requirements-dev.txt`: two advisories with no fixed
  version, both in functions the project never calls (the image library, known since 2026-12-22;
  a text-cleaning library the notebook exporter installs, new). The exporter's installed source was
  searched to confirm it never calls the affected function. Recorded under S21 and E4.
- Ruff 0.17.8 formats Python blocks inside `.md` files: tested on a scratch file, then
  `python -m ruff format --check .` over the project. None of its documents has a Python block, so
  nothing changed, and no `exclude` was added.
- Every edited document re-read; the files on the owner's PC compared byte for byte with the edited copies.

## Change log

How each change is checked: run `python -m pytest`, then build the page and open it. Rows
before 2026-12-22 are in DOCUMENTATION.md's build log, which says how each milestone was
checked.

| Date | What changed | How it was checked |
|---|---|---|
| 2027-01-01 | `docs/DISASTER_RECOVERY.md` renamed to `docs/Disaster-Recovery.md` (the standard's name, which the Desk and the code reviews look for), at the Desk's request, with `git mv`. Every mention updated in the documents, README, `.gitignore`, `requirements-lock.txt`, the deck source README and `tests/test_disaster_recovery.py`; the saved 2026-12-25 code review keeps the old name because it is an exact copy of what the Desk sent. Learning Guide rule 6 now names the new file. | Full test suite (the DR test reads the new path); `git grep DISASTER_RECOVERY` finds only the saved review |
| 2027-01-01 | E3 closed and security checklist S46 now Done: Dependabot alerts are on for the repository. | GitHub's reply to the push of `c4d1687` reported 2 moderate vulnerabilities on the default branch, the same count as the two advisories pip-audit found that day |
| 2027-01-01 | Instructions v18 and docs standard 15 adopted (Step 28): versions recorded (standard partial, E26), Learning Guide rules 10 and 13, Training Guide monthly audit of `requirements-dev.txt`, Technical-Design template 5, E26 retargeted, E28–E32 Desk items. Monthly routine, first part: `pip-audit` on both files found one new advisory with no fix, in a function nothing calls (S21, E4). The notebook re-run waits for E26. | 56 passed, 1 skipped (workspace); pip-audit; Ruff Markdown check; documents re-read |
| 2026-12-28 | Baseline committed (`a299b8e`; the hooks stopped the first try on 4 old findings in `train_model.py`, fixed). Full-history secret scan with gitleaks recorded in Security.md; `~$*` Office lock files git-ignored after the scan found one from 2026-09-20. | `gitleaks git --redact` on the owner's PC: 47 commits, no leaks found; hooks passed on commit and the tests on push |
| 2026-12-28 | Coding baseline adopted (instructions v17, Docs standard 14), in two commits: `c12707b`, the Ruff rules in `pyproject.toml` and a one-time Ruff fix and format of 24 files with no behaviour change; then the pre-commit hooks (`.pre-commit-config.yaml`, calling `venv/` not `.venv/`), the three `baseline/` scripts, pinned tools in `requirements-dev.txt`, and the seed, tree count and test share saved in `metadata.json` (with a test). 17 Ruff findings left in old code (E27). The deck now says "More than 50 automated tests" so adding a test no longer forces a re-export. Docs: Technical-Design template 4, the Data sources table moved into Tech stack with the standard's columns, README links the Development Guide, Training Guide monthly routine, Fallback Guide hook setup, Security before-push check. | Full suite 56 passed, 1 skipped (Claude's workspace); `ruff check` on new and changed code clean; `ruff format --check` clean; all nine notebooks pass `check_notebooks_ran.py`; the owner's first hook run is logged when it happens |
| 2026-12-27 | `docs/claude-project-files/_index.md` added for the Desk's request to keep local copies of the Claude project's .md files; the Claude project has none today, so the index records that. | Projects tool `project_info`: 0 documents, 0 uploads |
| 2026-12-27 | Code review fixes, E18–E24 (CR-2026-12-25-1 to -7): the page build refuses any folder but its own; duplicate lines removed from `export_deck.py`; broken config files give a ConfigError; the outside-data check names missing rows; the clipping test proves its name; the outside-resource test catches `//`, CSS `url()`/`@import` and look-alike hosts on every page; the Somalia caption corrected to four and every hand-typed page number filled from the new `site_build/page_facts.py`, with the deck, README and documentation counts pinned by tests. Deck slide "how" updated to 56 tests (deck source, Claude Slides artifact, exports re-made). | Full suite 55 passed, 1 skipped (Claude's workspace; the skip is the local-only EM-DAT table); a new test for each fix; build checked: page shows "four inputs" and 56 tests, and a `meat-prices` SITE_DIR is refused; PDF re-checked for 56 tests |
| 2026-12-25 | Publish skill added at `skills/publish/SKILL.md` (owner's OK, instructions v16), documented in the Learning Guide's "Skills and agents" section | Steps match the checks run on this week's publishes |
| 2026-12-25 | First code review (Local-LLM-Lab, commit `2617fa0`) saved as `docs/code-reviews/2026-12-25-Code-Review.md`; its eight owner-approved items filed as E18–E25. Technical-Design.md brought to template version 3 (Size column, decisions pointing to the Decisions table, test machine named, review row with link) and matched to `4bb269c`, which holds the BR-16 work (closes E25). Instructions v16 and Docs standard 12 adopted: Data sources table added; notebooks' environment cell filed as E26. | Review file copied byte-for-byte from the Desk's attachment; tests 46 passed, 1 skipped in Claude's workspace |
| 2026-12-24 | Milestone line under the page title ("All 27 milestones done · last: …") linked to a new Milestones section, both read from Site-Milestones.md at every build (asked for by the portfolio project). Done dates filled in from the git history for milestones 8–12 and 14–26; milestone names no longer mention the retired app. | New test for the line and table; full suite 46 passed, 1 skipped; page screenshotted at 1280 px and 390 px |
| 2026-12-24 | New public title “The 0.96 That Wasn’t: Stress-Testing a Life Expectancy Model”: page title, heading and lede (the number filled from `metadata.json`), back-bar label and document page titles; deck cover eyebrow (deck source, Claude Slides artifact and the three exports); README subtitle; new card screenshot. Card text sent to the owner for the portfolio project. | Page built and screenshotted at 1440 px and 390 px; deck PDF cover rendered; tests run |
| 2026-12-24 | Technical-Design.md written (Desk pilot, template version 1), matching code at `2617fa0`: architecture diagram, data model, interfaces, 15 business rules each tied to its code and test, decisions, quality, known gaps. Three rules have no direct test (E14–E16); the saved forest needing clipped inputs logged as E17. | Each claim checked against the code; `train_model.py` re-run in a scratch copy (37 s, R² 0.9603 / 0.901 reproduced); tests 45 passed, 1 skipped |
| 2026-12-24 | Fonts and notebook-script fix published (Schirko push) | Live page checked in a browser: Google Fonts gone, the font files return 200, the notebook page has 0 scripts, 0 outside requests |
| 2026-12-24 | The Desk's answers applied: E8, E9 and E11 closed (adopted in checklist version 3); Security.md gets the "Adds for schirko.com's S40: none" line and S50 "See S21"; deck charts stay in docs\presentation_charts\ | Documents re-read; tests run |
| 2026-12-23 | Instructions v15 applied: Site-Milestones "Instructions: 15"; E5 and E10 closed (name allowed on schirko.com/scott); Security, Project Brief and Learning Guide updated to match; Disaster-Recovery.md links Shared-Infrastructure-Recovery.md; git-command rule now starts with `cd`. Security checklist reply sent to the Desk. | Full test suite (DR test checks the milestone line); documents re-read |
| 2026-12-22 | Security checklist v3 filled in (Security.md). Fonts self-hosted; notebook pages carry no scripts; document links fixed. Docs standard v11 adopted (new documents listed in Step 27). Owner's name replaced by role in documents and comments. Disaster-Recovery.md: emergency plan and restore tests added, milestone 27. | 45 passed and 1 skipped (workspace); headless-browser check of the built pages; history secret scan; pip-audit |
