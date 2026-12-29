# Project Brief — Life Expectancy Predictor

*Written after the fact (2026-12-22): records the project as it is, not as it was planned.*

Kind of project: **Project** (a learning and portfolio piece with no brand and no customers), in
the sense of the IntelliDec Project Documents Standard, section 2.

## 1. Purpose

The project asks: **can you predict a country's life expectancy from its health and economic
indicators, and how well does that hold up for a country the model has never seen?** It began as
graduate data-science coursework. It became a portfolio piece that shows honest model evaluation:
- a headline score that doesn't flatter itself (R² 0.96 on a random split versus 0.90 on unseen
  countries);
- where the model fails, and whether it is fair to developing countries;
- testing the project's own recommended next step, and rejecting it when it didn't help.

## 2. Audience

- **Employers and interviewers** looking at the owner's portfolio. They reach the project page from
  the portfolio card at schirko.com/scott and need to understand it without being analysts.
- **Technical reviewers** who open the notebooks, tests and code on GitHub.
- How they find it: the portfolio card and the project's GitHub link. Every page is `noindex`, so it is
  not meant to be found through search.

## 3. Goals and how we'll measure them

| Goal | Measure | Status (2026-12-22) |
|---|---|---|
| A reviewer can follow the reasoning without running code | Eight explanatory notebooks, each step laid out as "what we are looking for / how to read it / what it means / what's next" | Done (milestone 23) |
| Every published number is reproducible | Automated tests compare saved results with the documents; a clean clone passes | 57 tests (2026-12-28); a clean clone passes 45 and skips 1 (local-only data) |
| The story can be told in an interview | A 17-slide deck with speaker notes, downloadable as PDF, PowerPoint and HTML | Done (milestone 24) |
| The whole thing can be rebuilt | [DISASTER_RECOVERY.md](DISASTER_RECOVERY.md), kept current by a test | Done (milestone 26) |

There is no launch and there are no users to count. The 3/6/12-month measures that business
projects use don't apply. The yardstick is whether a reviewer finds the results honest and clear.

## 4. Competitors and alternatives

Many public notebooks use the same Kaggle "Life Expectancy (WHO)" dataset. Most of them:
- report a random-split R² near 0.96 as the result;
- clip outliers on all rows before splitting (a leak);
- treat the dataset's zero health-spending entries as real zeros.

This project's difference is the **honest test**:
- countries held out entirely (GroupKFold);
- leak-free clipping (FoldWinsorizer);
- zeros treated as missing;
- a fairness check and calibrated uncertainty;
- a tested-and-rejected outside-data step.

## 5. Scope

**In:**
- Training and evaluation.
- The diagnostics and the analyses in `analysis/`.
- The explanatory notebooks.
- The static project page.
- The presentation.
- The documentation and the tests.

**Out** (named so they don't creep back):
- An interactive app (Streamlit was removed in milestone 17).
- A public prediction tool or API.
- Sub-national data (E7, noted only).
- Hosting the page itself (the schirko.com portfolio site does that).
- Any edit to the portfolio's own files (`scott/index.html`, `styles.css`, `backbar.css`).

## 6. Constraints

- **Cost:** free. It uses public data, runs on the owner's PC, and is hosted by the existing portfolio site.
- **Licences:**
  - EM-DAT data may not be redistributed, so it stays local.
  - UCDP data is CC BY 4.0 (credited).
- **Privacy:** no personal data. See [Security.md](Security.md). The owner's name appears only on the
  employer-portfolio pages, where the instructions allow it.
- **Publishing:** every page is `noindex`. This project writes only its own folder in the portfolio
  repository.

## 7. Assumptions and dependencies

- The schirko.com portfolio project keeps serving `scott/life-expectancy/` and owns the card that
  links to it.
- The WHO dataset stays as committed; its checksum is in DISASTER_RECOVERY.md.
- Owner: decisions in Enhancements-and-Bugs (E3, E6).

## 8. Brand

None. It is a portfolio project, published under the owner's portfolio at schirko.com/scott. It is not
part of an IntelliDec business brand.
