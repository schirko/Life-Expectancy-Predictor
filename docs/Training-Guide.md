# Training Guide — Life Expectancy Predictor

*Written 2026-12-22.* This guide covers day-to-day running from a known-good setup: the project
folder already exists with its venv and `.env`. For a new PC, see
[Fallback-Guide.md](Fallback-Guide.md). To rebuild everything, see
[Disaster-Recovery.md](Disaster-Recovery.md).

"Training" here means training people to run the project, though step 2 also trains the model.

All commands run in PowerShell from the project folder.

## 1. Open the project

```powershell
cd B:\Development\Python\Life-Expectancy-Predictor
venv\Scripts\Activate.ps1
git pull
```

In PyCharm, the interpreter is `venv\Scripts\python.exe` (Settings → Project → Python
Interpreter).

## 2. Retrain and re-run the analyses (only after the data, config or code changes)

```powershell
python train_model.py
python tune_hyperparameters.py
python -m analysis.leak_check
python -m analysis.fairness_check
python -m analysis.interval_calibration
python -m analysis.shrinkage_check
python -m analysis.external_data
python -m analysis.outside_data_check
```

- `train_model.py` writes `model/` and `data/clean_data.csv`. `tune_hyperparameters.py` is the slow one (about 1–3 minutes).
- The order matters. Disaster-Recovery.md section 5 lists the expected headline numbers.
- `analysis.external_data` needs the local EM-DAT file in `data\external\`.

## 3. Run the tests

The pre-commit hooks also run them on every `git push`, and Ruff, gitleaks and the notebook check on every
`git commit` (set up once, in the Fallback Guide). If a commit stops, read the message: Ruff may have fixed
and re-formatted a file (stage it again and commit), gitleaks found something that looks like a secret
(remove it), or a notebook wasn't run top to bottom (Run All in PyCharm and save).

```powershell
python -m pytest -q
```

All tests pass on the owner's PC (46 at milestone 27). A clean clone without the EM-DAT
table skips one.

## 4. Re-run the notebooks (only when results changed)

In PyCharm open each `notebooks\0N_*.ipynb` and choose *Run All*, in order 01 to 08. Run 03 before
05 and 06, because it writes `oof_predictions.csv`. Save each one; the page build publishes the
saved outputs.

## 5. Rebuild the presentation (only when the deck or its numbers change)

```powershell
python -m site_build.presentation_charts
python -m site_build.export_deck
```

The first command redraws the deck's charts. The second writes the PDF, PowerPoint and HTML into
`presentation\`. Copy any change to the slides into `presentation\deck_source\` first.

## 6. Build and publish the project page

```powershell
python -m site_build.build_site
```

It ends with "Site written to … (N pages, back bar and favicons verified)". Then commit and push
both repositories:

```powershell
git add -A ; git status
git commit -m "Describe the change" ; git push
```

```powershell
cd B:\Development\Python\Schirko
git add scott/life-expectancy ; git commit -m "Life expectancy: rebuild" ; git push
```

Coolify redeploys schirko.com from the Schirko repository. Open
<https://schirko.com/scott/life-expectancy/> to check.

Before each push, go through the checklist in [Security.md](Security.md#checklist-before-each-push).

## 7. Common problems

| Problem | Fix |
|---|---|
| Build stops with "portfolio root" | `.env` points at `scott\` instead of `scott\life-expectancy`. Fix `SITE_DIR`. |
| A test about EM-DAT or outside data is skipped | The local-only table is missing: run `python -m analysis.external_data` (needs the EM-DAT file). |
| `test_disaster_recovery` fails | A new script or notebook isn't named in Disaster-Recovery.md, or its milestone line is behind the build log. Update the guide. |
| `export_deck` says Chromium is missing | `python -m playwright install chromium` once. |
| The page shows old files after a push | Wait for Coolify's deploy, then hard-refresh (Ctrl+F5). |

## Upkeep

Each item done is logged in the change log of
[Beginning-End-Development-Guide.md](Beginning-End-Development-Guide.md).

| How often | Job | How |
|---|---|---|
| Monthly | Coding-baseline routine | `python -m pip_audit -r requirements-lock.txt`, `python -m pip_audit -r requirements-dev.txt` (the tools are checked too, standard 15), then `python baseline\rerun_notebooks.py` (re-runs every notebook into a temporary folder; the committed notebooks don't change). Each problem becomes a task; log the run in the Development Guide's change log. |
| Monthly | Dependency updates | Fix or record each finding (E4). `pip list --outdated` shows what can be raised. Raise versions on purpose, run the tests, and refresh `requirements-lock.txt` with `pip freeze`. |
| Monthly | Backups | Check that the owner's local backup holds the project folder, including the local-only EM-DAT file and `notes/`. |
| Quarterly | Restore test | Fresh clone into a temporary folder, new venv, `pip install -r requirements-lock.txt`, `python -m pytest`. Log it in Disaster-Recovery.md "Restore tests". |
| Quarterly | Link check | Open the live page; click the notebooks, documents, the GitHub link and each presentation download. |
| Quarterly | Git-history secret scan | The two `git log -G` searches in the IntelliDec security checklist ("How to check from here"). Record the date in Security.md (S35). |
| Yearly | Goals review | Re-read [Project-Brief.md](Project-Brief.md). Is the page still accurate, and is anything worth adding (E7)? |

No outside data service is called at run time, so no periodic live call is needed. The data was
downloaded once and its checksums are recorded.
