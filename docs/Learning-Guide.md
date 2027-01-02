# Learning Guide — Life Expectancy Predictor

*Written 2026-12-22. A plain-language guide to what was built, why, what was learned, and what
the next person (or Claude session) needs to know to carry on confidently. The reasons behind the
choices are in the Decisions table of
[Beginning-End-Development-Guide.md](Beginning-End-Development-Guide.md), and are not repeated here.*

## What was built, in one page

1. **A model.** A Random Forest (200 decision trees) learns life expectancy from 13 indicators.
   The data is 2,928 country-years: 183 countries, 2000–2015, from the WHO via Kaggle.
   Examples of the indicators:
   - adult mortality;
   - HIV/AIDS deaths;
   - schooling;
   - income composition.
2. **An honest test.** The model is scored twice.
   - **Random split:** R² 0.96. This flatters the model, because a country's other years sit in
     training.
   - **Whole countries held out (GroupKFold by country):** R² 0.90, an average miss of 2.14 years.
     This second number is the one to trust.
3. **Checks on the model.**
   - Where it fails: it pulls extreme countries toward the middle.
   - Whether it is fair: developed versus developing countries.
   - Whether its uncertainty band means what it says: an 80% band, sized per group.
   - Whether better settings, other algorithms or outside data help. None did.
4. **A page and a story.** A static project page at <https://schirko.com/scott/life-expectancy/>,
   with eight explanatory notebooks and a 17-slide presentation. All of it is generated from the
   saved results by `site_build/`.
5. **Proof it still works.** 57 automated tests (2026-12-28), run on every push by GitHub Actions. A
   disaster-recovery guide that a test keeps current.

## How the pieces fit

```mermaid
flowchart LR
  A[data/Life_Expectancy_WHO_Data.csv] --> B[train_model.py]
  C[config/who_life_expectancy.yaml] --> B
  B --> D[model/*.json, rf_model.joblib, clean_data.csv]
  D --> E[analysis/*.py]
  E --> D
  D --> F[notebooks 01-08<br/>saved outputs]
  D --> G[site_build/build_site.py]
  F --> G
  H[presentation/ exports<br/>made by export_deck.py] --> G
  G --> I[Schirko repo<br/>scott/life-expectancy/]
  I --> J[schirko.com<br/>deployed by the portfolio site]
```

**How to read it:** files on the left feed the scripts in the middle, which write results that
the page build turns into the published folder. **What it means:** nothing on the page is typed
by hand. Change the data or a script, re-run, rebuild, and every number follows.

## What was learned

- **The test matters more than the model.** Four different algorithms scored the same on unseen
  countries (milestone 12). The limit is the data, not the method.
- **Leaks hide in cleaning.** Clipping outliers on all rows before splitting let the test rows set
  the limits. It was fixed and measured (milestone 16). One small leak of the same kind is still
  open (E1).
- **Zeros can mean "missing".** 606 rows reported 0% health spending (milestone 21).
- **Test your own recommendations.** The project recommended outside data, and then tested it on
  unseen countries. It didn't help, and the reporting-quality inputs made it worse (milestone 25).
  The rejected idea is part of the story.
- **Security reviews find real things, even on a static page.** The 2026-12-22 review found
  scripts and fonts loaded from other sites. They are now removed.

## What the next person needs to know

- **Start here:**
  1. [FINDINGS.md](FINDINGS.md) for the conclusions.
  2. [DOCUMENTATION.md](DOCUMENTATION.md) for the method and the build log.
  3. [Enhancements-and-Bugs.md](Enhancements-and-Bugs.md) for what's open.
- **Running it:** [Training-Guide.md](Training-Guide.md). A new PC: [Fallback-Guide.md](Fallback-Guide.md).
  Everything lost: [DISASTER_RECOVERY.md](DISASTER_RECOVERY.md).
- **The presentation** is built from `presentation/deck_source/` by `site_build/export_deck.py`.
  A Claude Slides artifact also exists; see `presentation/README.md`.
- **The Claude Doc** "Life Expectancy Predictor: Project Documentation" mirrors DOCUMENTATION.md
  and FINDINGS.md. The local `docs/` folder wins if they disagree.
- **Other files in this project** (not part of the standard set):
  - `docs/FINDINGS.md`: the plain-English findings.
  - `docs/presentation_charts/`: the deck's charts.
  - `presentation/README.md`: the deck's files.
  - `notes/`: the owner's own notes, local only.

## Skills and agents

| Name | What it does | Model | How it was tested |
|---|---|---|---|
| `skills/publish/SKILL.md` (Claude skill "life-expectancy-publish", added 2026-12-25 with the owner's OK) | The repeated publish run: tests, deck check, the owner's two git blocks, then a live-page check of the title, milestone line, fonts, notebook scripts, presentation files and outside requests | None (Claude follows the steps; no local model) | Written from the checks used on the 2026-12-22 to 2026-12-25 publishes. Its live-page check is the one that confirmed the fonts fix, the new title and the milestone line. |

The skill only reads and checks. A person runs every git command (security checklist S49).

## Rules for working on this project

One line each, with why. This is the one place they live.

1. **Write only `scott/life-expectancy/` and the card screenshot in the Schirko repository.**
   Never write `scott/index.html`, `styles.css` or `backbar.css`; card text goes to the owner to
   pass on. *Why:* the portfolio project owns those files; one owner per file avoids clashes.
2. **Every page is `noindex`.** *Why:* the portfolio is for employers, not search.
3. **No outside scripts, fonts or stylesheets on the page.** Fonts go in `site_build/fonts/`.
   *Why:* security checklist S24 and S40; a test enforces it.
4. **EM-DAT files never go in git.** *Why:* EM-DAT's terms forbid redistribution; `.gitignore`
   and a test enforce it.
5. **Keep `notes/` out of commits.** *Why:* they are the owner's private notes.
6. **Every milestone updates `docs/DISASTER_RECOVERY.md` and bumps its "Last reviewed at
   milestone" line.** *Why:* the rebuild guide must match the project; a test checks it against
   the build log.
7. **Any change to the deck is copied into `presentation/deck_source/` before exporting.**
   *Why:* the exports are made from that copy.
8. **Every published number comes from saved results, never typed by hand.** *Why:*
   `tests/test_results_and_docs.py` compares the documents with the results.
9. **Documents are written for a non-analyst.** Use the headings "What we are looking for / How
   to read it / What it means / What's next and why". *Why:* the owner and employers read them.
10. **Refer to people by role ("the owner"), never by name, in documents and code.** *Why:* standard
    rule 13. The exception: the project page and deck are on the employer portfolio
    (schirko.com/scott), which may show the owner's name and photo, never his personal email
    (instructions v18, docs standard 15).
11. **Never put a secret in code, documents or git.** The project has none today; keep it so.
    *Why:* the repository is public.
12. **Give git and PowerShell commands as one or two copy-paste blocks per step, starting with
    `cd` into the project folder and then the venv activation.** The owner runs them himself. *Why:* the owner's working preference.
13. **Use helper agents when they help, and say in a line what each one does.** Prefer the free local
    models for bulk work; decisions, hard-to-undo changes and anything that reaches outside the PC stay
    with the chat and the owner. Before a long run on the graphics card, check `ollama ps` and
    `nvidia-smi`. *Why:* instructions v18 replaced the old "ask first" rule (2027-01-01); the card is
    shared by every project.
14. **Run the tests after each change and the full suite before each push.** *Why:* the
    project's quality bar.
15. **Any TODO found goes on Enhancements-and-Bugs.md.** *Why:* it's the one task list.
16. **Keep the Site-Milestones.md table in its exact five-column format, and keep "Streamlit" out of milestone names.** *Why:* the page build reads the table into the line under the title and the Milestones section, and a test keeps the retired app's name off the page.
17. **Leave the pre-commit hooks on; use `git commit --no-verify` only in an emergency, and say so in the change log.** *Why:* they are the coding baseline's automatic Ruff, secret and notebook checks, and the code review notes any commit that skipped them.
