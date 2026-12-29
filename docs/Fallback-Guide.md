# Fallback Guide — Life Expectancy Predictor

*Written 2026-12-22.* This guide takes you from a new PC to a running project: code, local setup,
tests and the page build. Everything outside the PC is in
[DISASTER_RECOVERY.md](DISASTER_RECOVERY.md): where the data comes from (with checksums), the
expected numbers, the presentation and the hosting boundary. The server itself belongs to the
schirko.com portfolio project and the shared server document.

## 1. Install

- **Python 3.14** from python.org, with "Add to PATH" ticked. The project works on 3.12 or later;
  CI uses 3.12.
- **Git**, signed in to GitHub.
- **PyCharm**, for the notebooks.

## 2. Clone and set up

```powershell
cd B:\Development\Python
git clone https://github.com/schirko/Life-Expectancy-Predictor.git
cd Life-Expectancy-Predictor
python -m venv venv
venv\Scripts\Activate.ps1
pip install -r requirements-lock.txt
python -m playwright install chromium
Copy-Item .env.example .env
pip install -r requirements-dev.txt
python -m pre_commit install
```

- **Coding-baseline hooks.** Install gitleaks once per PC (`winget install Gitleaks.Gitleaks`, then check
  `gitleaks version` in a new terminal). `pre_commit install` then makes git run Ruff, gitleaks and the
  notebook check on every commit and the tests on every push. The hooks call `venv\Scripts\python.exe`, so
  the environment must be named `venv`.

- `requirements-lock.txt` pins every package. If a version won't install on a newer Python, use the
  loose lists instead: `pip install -r requirements.txt -r requirements-dev.txt -r site_build/requirements-site.txt ipykernel`.
- **Configuration.** `.env` holds one setting, `SITE_DIR`: the folder the page is built into,
  `B:\Development\Python\Schirko\scott\life-expectancy`. It is not a secret, but `.env` stays out of
  git. There are no keys or passwords to set.
- **Local-only data.** Restore `data\external\emdat_epidemics_2000_2015.xlsx` from the backup, or
  download it again (DISASTER_RECOVERY.md section 3). Then run `python -m analysis.external_data`.
- **PyCharm.** Open the folder, then Settings → Project → Python Interpreter → Add → Existing →
  `venv\Scripts\python.exe`.
- **The portfolio repository** (`Schirko`, cloned into `B:\Development\Python\Schirko`) is needed
  to publish. It is owned and set up by the portfolio project.

## 3. Check it runs

```powershell
python -m pytest -q
python -m site_build.build_site
```

- The tests should all pass. On a clone without the EM-DAT table, one test is skipped.
- The build ends with "back bar and favicons verified".
- The committed results and notebooks already hold their outputs, so nothing needs retraining. To
  retrain, follow [Training-Guide.md](Training-Guide.md) step 2.

## 4. Renaming or moving the project folder

The folder has moved once already, from `D:\_Dev\Python` to `B:\Development\Python`. Do this for
any future move:

1. **Rebuild the venv.** Its `.exe` launchers keep the old path. Delete `venv\`, then run
   `python -m venv venv`, `venv\Scripts\Activate.ps1` and `pip install -r requirements-lock.txt`.
2. **PyCharm.** Point the interpreter at the new `venv\Scripts\python.exe`.
3. **`.env`.** Update `SITE_DIR` if the Schirko folder moved too.
4. **Other tools that know the path.**
   - IntelliDec Desk's `projects.json`.
   - The owner's backup job.
   - The Claude project instructions and memory.
5. **This project's documents** that name the path:
   - this file;
   - Training-Guide.md;
   - DISASTER_RECOVERY.md section 2;
   - the Development Guide's Overview;
   - `.env.example`.
6. Run the tests and the page build to confirm.
