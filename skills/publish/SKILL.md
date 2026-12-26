---
name: life-expectancy-publish
description: Use when the Life Expectancy Predictor project page (schirko.com/scott/life-expectancy) needs rebuilding and publishing after a change, or the owner asks to publish, push or check the live page.
---

# Publish the Life Expectancy Predictor page

The master copy of this skill is `B:\Development\Python\Life-Expectancy-Predictor\skills\publish\SKILL.md`.
It is documented in the project's Learning Guide ("Skills and agents").

**When:** after any change that shows on the page: results, notebooks, the deck, the template, documents
that are published (FINDINGS, DOCUMENTATION) or `Site-Milestones.md` (the page reads its milestone line
and table from it).

**Who does what:** Claude prepares and checks; the owner runs git and the build on his PC. Claude never
writes `scott/index.html`, `styles.css` or `backbar.css` in the Schirko repository. Card text goes to the
owner to pass to the portfolio project.

## Steps

1. **Before handing over commands**
   - Every changed file is written to the project folder and verified (re-stage and compare).
   - The full test suite passes in Claude's workspace (`python -m pytest -q`). State the count and the
     expected skip (the EM-DAT table is local-only).
   - If the deck changed: the change is in `presentation/deck_source/`, the exports were re-made with
     `python -m site_build.export_deck`, and the Claude Slides artifact matches.
   - The change is recorded in the Development Guide's change log.

2. **Give the owner two blocks** (project first, then the portfolio):

   ```powershell
   cd B:\Development\Python\Life-Expectancy-Predictor
   venv\Scripts\Activate.ps1
   python -m pytest -q
   python -m site_build.build_site
   git add -A ; git commit -m "<what changed>" ; git push
   ```

   ```powershell
   cd B:\Development\Python\Schirko
   git add scott/life-expectancy ; git status
   git commit -m "Life expectancy: <what changed>" ; git push
   ```

   Add `scott/images/screenshots/life-expectancy.png` to the second block only when the card screenshot
   was remade.

3. **Read the push lines the owner pastes.**
   - A line from the project repository moves its master (check with `git fetch` and `git log origin/master`).
   - Only the Schirko push changes the live page. If the owner pasted only one line, say which one is
     still missing.

4. **Check the live page** in the built-in browser. Coolify can serve old and new versions for about a
   minute during a deploy, so retry with `cache: 'no-store'` before calling anything wrong. Check:
   - `<title>` and `<h1>` match the template;
   - the `.ms-line` text matches `milestone_line()` for the current `Site-Milestones.md`, and
     `table.ms` has one row per milestone;
   - no `fonts.googleapis` on the page, and `fonts/inter-latin-400-normal.woff2` answers 200;
   - a notebook page has 0 `<script>` tags;
   - every `presentation/` link answers 200, and the PDF's byte size equals the local export's;
   - no outside requests (`performance.getEntriesByType('resource')` lists only schirko.com).

5. **Report briefly:** what is live, what was checked, and any step still waiting on the owner. Then
   give the three bullets (finished, top open items, roadblocks).

## Don'ts

- Don't push or run git on the owner's behalf.
- Don't edit the portfolio's own files.
- Don't report the page live from a push line alone. Check it.
