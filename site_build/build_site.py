"""Build the static project page for the Life Expectancy Predictor.

Run from the project folder:   python -m site_build.build_site

What it does (same recipe as the meat-prices project, decision D36 there):
  1. Redraws every chart as a PNG from the saved model results (model/*.json)
     and the cleaned data (data/clean_data.csv).
  2. Fills the numbers into site_build/site_template.html -> index.html.
  3. Exports the notebooks in notebooks/ to HTML (using the outputs saved in them).
  3b. Publishes the exported presentation from presentation/, if any (milestone 24).
  4. Turns docs/DOCUMENTATION.md into an HTML page.
  Every page gets a "back" bar and a noindex tag.

Where it writes: the folder named by SITE_DIR in .env (the owner's PC: the Schirko
portfolio folder, served at schirko.com/scott/life-expectancy/). With no SITE_DIR
it writes to a git-ignored site/ folder inside the project.

This page is the project's public face; the project has no app (Streamlit was
removed on 2026-11-15, milestone 17).
"""

from __future__ import annotations

import html as htmllib
import json
import os
import re
import shutil
from datetime import date
from pathlib import Path
from string import Template

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import mistune  # noqa: E402
import nbformat  # noqa: E402
import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402
from nbconvert import HTMLExporter  # noqa: E402

from site_build.page_facts import page_facts  # noqa: E402

ROOT = Path(__file__).resolve().parent.parent
GITHUB = "https://github.com/schirko/Life-Expectancy-Predictor"
NOINDEX = '<meta name="robots" content="noindex, nofollow">'


def _read_dotenv() -> None:
    """Load KEY=VALUE lines from .env (no extra package needed)."""
    env = ROOT / ".env"
    if env.exists():
        for line in env.read_text(encoding="utf-8").splitlines():
            line = line.strip()
            if line and not line.startswith("#") and "=" in line:
                k, v = line.split("=", 1)
                os.environ.setdefault(k.strip(), v.strip().strip('"').strip("'"))


_read_dotenv()
SITE_DIR = Path(os.getenv("SITE_DIR", "").strip() or ROOT / "site")

# Ownership rule (2026-11-16): this project writes ONLY inside its own folder,
# schirko.com/scott/life-expectancy/ (plus its card screenshot, added by hand).
# The portfolio project owns scott/index.html and scott/styles.css; never write
# them. Card changes go to the portfolio project as text. Stop if SITE_DIR
# points at the portfolio root instead of this project's folder.
# CR-2026-12-25-1: also refuse any other folder (another project's page, a typo), so the
# only allowed outputs are a folder named "life-expectancy" or the project's own site/.
OWN_FOLDER_NAME = "life-expectancy"


def check_site_dir(site_dir: Path) -> None:
    """Stop unless site_dir is this project's own output folder."""
    site_dir = Path(site_dir)
    if site_dir.name.lower() == "scott" or (site_dir / "styles.css").exists():
        raise SystemExit(
            f"SITE_DIR={site_dir} looks like the portfolio root. This build may only write "
            "inside scott/life-expectancy/; check SITE_DIR in .env."
        )
    if site_dir.name.lower() != OWN_FOLDER_NAME and site_dir.resolve() != (ROOT / "site").resolve():
        raise SystemExit(
            f"SITE_DIR={site_dir} is not this project's folder. This build writes only to a folder named "
            f"'{OWN_FOLDER_NAME}' (the portfolio's scott/life-expectancy/) or to site/ inside the project; "
            "check SITE_DIR in .env."
        )


check_site_dir(SITE_DIR)


# The eight explanatory notebooks (milestones 23 and 25), in reading order, then the original
# practicum notebook as "where it started". Each file is committed with its outputs
# saved, and the build exports those outputs; it never re-runs a notebook.
NOTEBOOKS = {
    "01_the_data.ipynb": (
        "The data: what's in it, and its hidden problems",
        'What a row is, what each column measures, blank values, zeros that mean "not reported", '
        "impossible BMI values, and six mislabelled countries.",
    ),
    "02_cleaning_and_the_leak.ipynb": (
        "Cleaning: gaps, false zeros, and outliers (and a leak)",
        "How gaps are filled from each country's own history, how extreme values are tamed, and the "
        "data leak in the original clipping step: real but tiny, and now fixed.",
    ),
    "03_the_model_and_the_honest_test.ipynb": (
        "The model, and the honest test",
        "The random forest, trained live. Why the random-split score (0.96) flatters, and what the "
        "unseen-country score (0.90, about 2.1 years) really measures.",
    ),
    "04_what_drives_the_predictions.ipynb": (
        "What drives the predictions",
        "Three inputs do nearly all the work: HIV/AIDS deaths, adult mortality and the income index. "
        "How each one moves the prediction, and why that matches what is known.",
    ),
    "05_where_the_model_fails.ipynb": (
        "Where the model fails, and why it can't be patched afterwards",
        "The hardest countries, the regression-to-the-mean pattern, and the test that shows "
        "after-the-fact corrections make things worse.",
    ),
    "06_fairness_and_the_uncertainty_band.ipynb": (
        "Is it fair to developing countries? And an honest uncertainty band",
        "A real but modest accuracy gap (0.4 years), and an uncertainty band that was overconfident "
        "for developing countries until it was resized per group.",
    ),
    "07_what_did_not_help.ipynb": (
        "What didn't help: other algorithms, tuning, and corrections",
        "Four algorithms raced, 36 settings tuned, corrections tested. The limit is the inputs, "
        "not the method, and that points to the next step.",
    ),
    "08_outside_data.ipynb": (
        "Outside data: does knowing about war and epidemics help?",
        "The project's own recommendation, tested: conflict deaths, epidemic events and reporting-quality signals "
        "added as inputs. None helped, one hurt, and the notebook explains why.",
    ),
    "Life_Expectancy_Claude.ipynb": (
        "Where it started: the original practicum notebook",
        "The graduate coursework this project grew from: first cleaning, exploration and a comparison "
        "of regression models. Kept as history.",
    ),
}
DOC_PAGES = {"FINDINGS.md": "Findings", "DOCUMENTATION.md": "Project documentation"}

# The presentation (milestone 24). The owner exports it from the Slides deck's Share > Export
# menu into presentation/; the build publishes whichever files exist under these names,
# makes the slide images and cover from the PDF, and adds a section to the page.
# file -> (label, note)
PRESENTATION_DIR = ROOT / "presentation"
PRESENTATION_FILES = {
    "life-expectancy-story.pdf": ("PDF", "For reading or printing"),
    "life-expectancy-story.pptx": ("PowerPoint", "Slide pictures with speaker notes"),
    "life-expectancy-story.html": ("Web page", "One file, works offline"),
    "life-expectancy-story-slides.zip": ("Slide images", "Every slide as a PNG, zipped"),
}
SLIDE_WIDTH = 1920  # pixels, for the PNGs made from the PDF

# Shared "back to portfolio" bar. The portfolio owns /scott/backbar.css; link to it,
# never copy or restyle the .sx- classes. Absolute /scott/ paths work at any depth.
BACKBAR_CSS = (
    '<link rel="stylesheet" href="/scott/backbar.css">\n'
    '<link rel="icon" href="/scott/favicon.ico" sizes="32x32">\n'
    '<link rel="icon" type="image/png" sizes="16x16" href="/scott/favicon-16.png">\n'
    '<link rel="icon" type="image/png" sizes="32x32" href="/scott/favicon-32.png">\n'
    '<link rel="apple-touch-icon" href="/scott/apple-touch-icon.png">'
)  # stylesheet and favicons are owned by the portfolio
BACK_BAR = (
    '<div class="sx-backbar">'
    '<a class="sx-back" href="/scott/">'
    '<svg aria-hidden="true" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.2" '
    'stroke-linecap="round" stroke-linejoin="round"><path d="M19 12H5"/><path d="m12 19-7-7 7-7"/></svg>'
    " Portfolio</a>"
    '<span class="sx-crumb">The 0.96 That Wasn’t</span>'
    '<span class="sx-links"><a href="/scott/life-expectancy/">Overview</a>'
    '<a href="/scott/life-expectancy/#notebooks">Notebooks</a>'
    '<a href="/scott/life-expectancy/docs/FINDINGS.html">Findings</a>'
    '<a href="/scott/life-expectancy/docs/DOCUMENTATION.html">Docs</a></span>'
    "</div>"
)

DOC_PAGE = """<!doctype html>
<html lang="en"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
{noindex}
{backbar_css}
<title>{title} - The 0.96 That Wasn’t</title>
<style>
:root{{--bg:#f6f5f1;--ink:#1c211e;--muted:#4a524d;--line:#e2e0d8;--accent:#2E6A4C;--code:#ecebe4}}
@media (prefers-color-scheme:dark){{:root{{--bg:#151a17;--ink:#eceae4;--muted:#b0b8b2;--line:#34403a;--accent:#6fc79a;--code:#222b26}}}}
body{{margin:0;background:var(--bg);color:var(--ink);font:17px/1.65 Inter,system-ui,sans-serif}}
a{{color:var(--accent)}}
main{{max-width:860px;margin:0 auto;padding:12px 20px 60px}}
table{{border-collapse:collapse;display:block;overflow-x:auto;margin:16px 0}}
th,td{{border:1px solid var(--line);padding:6px 10px;text-align:left;vertical-align:top;font-size:15px}}
th{{background:var(--code)}}
code{{background:var(--code);padding:1px 5px;border-radius:4px;font-size:.92em}}
pre{{background:var(--code);padding:12px;border-radius:8px;overflow-x:auto}}pre code{{padding:0}}
</style></head><body>
{back}
<main>{body}</main></body></html>"""


# ---------------------------------------------------------------- charts
INK, MUTED, GREEN, WARM, BLUE = "#1c211e", "#5f6762", "#2E6A4C", "#B26B16", "#2F6690"


def _style(ax):
    for s in ("top", "right"):
        ax.spines[s].set_visible(False)
    for s in ("left", "bottom"):
        ax.spines[s].set_color("#bbb")
    ax.tick_params(colors=MUTED)
    ax.xaxis.label.set_color(MUTED)
    ax.yaxis.label.set_color(MUTED)
    ax.title.set_color(INK)


def _save(fig, name: str) -> None:
    fig.savefig(SITE_DIR / "images" / name, dpi=160, bbox_inches="tight", facecolor="white")
    plt.close(fig)


def showdown(diag: dict) -> list:
    """(model name, R² on unseen countries), best first, from diagnostics.json."""
    rows = diag["model_showdown"]["models"]
    return sorted(((r["model"], r["r2_mean"]) for r in rows), key=lambda t: -t[1])


MILESTONES_MD = ROOT / "docs" / "Site-Milestones.md"


def read_milestones(path: Path = MILESTONES_MD) -> list:
    """Rows of the milestone table in docs/Site-Milestones.md (# | Milestone | Status |
    Target date | Done date), read fresh at every build so the page never drifts from it."""
    rows = []
    for line in path.read_text(encoding="utf-8").splitlines():
        cells = [c.strip() for c in line.strip().strip("|").split("|")]
        if len(cells) == 5 and cells[0].isdigit():
            rows.append(
                {"n": int(cells[0]), "name": cells[1], "status": cells[2], "target": cells[3], "done": cells[4]}
            )
    if not rows:
        raise SystemExit(f"No milestone rows found in {path}")
    return rows


def milestone_line(rows: list) -> str:
    """One line for under the page title (asked for by the portfolio project, 2026-12-24):
    "All N milestones done · last: <name> (<date>)" when every row is Done, otherwise
    "Milestone k of N · <name>" for the first row that isn't Done."""
    total = len(rows)
    open_rows = [r for r in rows if r["status"] != "Done"]
    if not open_rows:
        last = max(rows, key=lambda r: r["n"])
        when = f" ({last['done']})" if last["done"] not in ("", "\u2014", "-") else ""
        return f"All {total} milestones done \u00b7 last: {last['name']}{when}"
    cur = open_rows[0]
    return f"Milestone {cur['n']} of {total} \u00b7 {cur['name']} ({cur['status'].lower()})"


def milestones_table(rows: list) -> str:
    body = "\n".join(
        f"<tr><td>{r['n']}</td><td>{htmllib.escape(r['name'])}</td><td>{htmllib.escape(r['status'])}</td>"
        f"<td>{htmllib.escape(r['done'])}</td></tr>"
        for r in rows
    )
    return (
        '<table class="ms"><thead><tr><th>#</th><th>Milestone</th><th>Status</th><th>Done</th></tr></thead>'
        f"<tbody>\n{body}\n</tbody></table>"
    )


def make_charts(diag: dict, facts: dict) -> None:
    (SITE_DIR / "images").mkdir(parents=True, exist_ok=True)
    fonts = SITE_DIR / "fonts"
    fonts.mkdir(parents=True, exist_ok=True)
    for f in (ROOT / "site_build" / "fonts").glob("*.woff2"):
        shutil.copy2(f, fonts / f.name)
    g = diag["group_cv"]

    # 1. Two honest scores: random split vs unseen countries (per fold)
    fig, ax = plt.subplots(figsize=(8, 4.2))
    folds = range(1, 6)
    ax.plot(
        folds, g["random"]["fold_r2"], "o-", color=WARM, lw=2.2, label="Random split (country's other years leak in)"
    )
    ax.plot(folds, g["group"]["fold_r2"], "o-", color=GREEN, lw=2.2, label="Unseen countries (honest)")
    ax.set_ylim(0.84, 1.0)
    ax.set_xticks(list(folds))
    ax.set_xlabel("Cross-validation fold")
    ax.set_ylabel("R² (1.0 = perfect)")
    ax.set_title("The same model, scored two ways", loc="left", fontweight="bold")
    ax.legend(frameon=False, loc="center right", labelcolor=INK)
    _style(ax)
    _save(fig, "two_scores.png")

    # 2. Actual vs predicted (held-out test rows)
    r = diag["residuals"]
    fig, ax = plt.subplots(figsize=(6.2, 6))
    ax.scatter(r["y_test"], r["y_pred"], s=14, alpha=0.45, color=GREEN, edgecolors="none")
    lo, hi = min(r["y_test"]), max(r["y_test"])
    ax.plot([lo, hi], [lo, hi], "--", color=MUTED, lw=1.2)
    ax.set_xlabel("Actual life expectancy (years)")
    ax.set_ylabel("Predicted (years)")
    ax.set_title(f"Predicted vs actual, {facts['n_holdout_rows']:,} held-out rows", loc="left", fontweight="bold")
    _style(ax)
    _save(fig, "actual_vs_predicted.png")

    # 3. Permutation importance
    pi = sorted(diag["permutation_importance"], key=lambda d: d["importance_mean"])[-8:]
    fig, ax = plt.subplots(figsize=(8, 4.2))
    ax.barh(
        [p["feature"].replace("_", " ") for p in pi],
        [p["importance_mean"] for p in pi],
        xerr=[p["importance_std"] for p in pi],
        color=GREEN,
        ecolor="#999",
    )
    ax.set_xlabel("Drop in R² when the input is scrambled")
    ax.set_title("What the model leans on (permutation importance)", loc="left", fontweight="bold")
    _style(ax)
    _save(fig, "importance.png")

    # 4. Hardest countries
    hard = sorted(g["per_group_error"], key=lambda d: -d["mean_abs_error"])[:10][::-1]
    fig, ax = plt.subplots(figsize=(8, 4.6))
    ax.barh([h["group"] for h in hard], [h["mean_abs_error"] for h in hard], color=WARM)
    ax.axvline(
        g["median_group_error"],
        color=MUTED,
        ls="--",
        lw=1.2,
        label=f"Median country: {g['median_group_error']:.1f} yrs",
    )
    ax.legend(frameon=False, loc="lower right", labelcolor=INK)
    ax.set_xlabel("Average miss when the country is held out (years)")
    ax.set_title("The ten hardest countries to predict", loc="left", fontweight="bold")
    _style(ax)
    _save(fig, "hardest.png")

    # 5. Model showdown
    sd = showdown(diag)
    names = [n for n, _ in sd][::-1]
    vals = [v for _, v in sd][::-1]
    fig, ax = plt.subplots(figsize=(8, 3.4))
    ax.barh(names, vals, color=[GREEN if "deployed" in n else "#9fb8aa" for n in names])
    for i, v in enumerate(vals):
        ax.text(v + 0.004, i, f"{v:.3f}", va="center", color=INK, fontsize=10)
    ax.set_xlim(0.7, 0.96)
    ax.set_xlabel("R² on unseen countries")
    ax.set_title("Four algorithms, same unseen countries", loc="left", fontweight="bold")
    _style(ax)
    _save(fig, "showdown.png")


def make_shrinkage_chart(shr: dict) -> None:
    """Average error by tenth of the true values vs by tenth of the predictions."""
    d = shr["decile_bias_raw"]
    x = np.arange(1, 11)
    fig, ax = plt.subplots(figsize=(8, 3.8))
    ax.axhline(0, color="#bbb", lw=1)
    ax.plot(x, d["by_true_value"], "o-", color=WARM, lw=2.2, label="Grouped by true life expectancy")
    ax.plot(x, d["by_prediction"], "o-", color=GREEN, lw=2.2, label="Grouped by the model's prediction")
    ax.set_xticks(x)
    ax.set_xticklabels(["lowest"] + [""] * 8 + ["highest"])
    ax.set_xlabel("Tenth of the rows (unseen countries)")
    ax.set_ylabel("Average error, years (actual - predicted)")
    ax.set_title("The pull toward the middle is regression to the mean, not a bias", loc="left", fontweight="bold")
    ax.legend(frameon=False, labelcolor=INK, loc="lower right")
    _style(ax)
    _save(fig, "shrinkage.png")


def make_fairness_chart(fair: dict) -> None:
    """Average miss for developed vs developing countries, overall and inside
    the same life-expectancy bands (corrected Status labels)."""
    r = fair["corrected_labels"]
    labels, dev, dvg = ["All rows"], [r["groups"]["Developed"]["mae"]], [r["groups"]["Developing"]["mae"]]
    for b in r["by_life_expectancy_band"]:
        if b.get("Developed", {}).get("n_countries", 0) >= 5 and b.get("Developing", {}).get("n_countries", 0) >= 5:
            labels.append(f"Life exp. {b['band']}")
            dev.append(b["Developed"]["mae"])
            dvg.append(b["Developing"]["mae"])
    x = np.arange(len(labels))
    fig, ax = plt.subplots(figsize=(8, 3.8))
    ax.bar(x - 0.2, dev, 0.4, color=BLUE, label="Developed")
    ax.bar(x + 0.2, dvg, 0.4, color=WARM, label="Developing")
    for i, (a, b) in enumerate(zip(dev, dvg)):
        ax.text(i - 0.2, a + 0.04, f"{a:.2f}", ha="center", color=INK, fontsize=9)
        ax.text(i + 0.2, b + 0.04, f"{b:.2f}", ha="center", color=INK, fontsize=9)
    ax.set_xticks(x)
    ax.set_xticklabels(labels)
    ax.set_ylabel("Average miss, unseen countries (years)")
    ax.set_title("Developing countries are missed by more, even like for like", loc="left", fontweight="bold")
    ax.legend(frameon=False, labelcolor=INK)
    _style(ax)
    _save(fig, "fairness.png")


# ------------------------------------------------------------ notebooks/docs
def strip_notebook_scripts(html: str) -> str:
    """Remove the scripts nbconvert's lab template adds: require.js and MathJax from a CDN,
    MathJax's inline configuration, and a Mermaid loader. These notebooks have no
    equations, diagrams or widgets, so the scripts do nothing here, but they load code
    from another site without integrity checks and add inline scripts that a strict
    Content Security Policy would block (security checklist S11, S24; 2026-12-22).
    If a notebook ever needs equations, render them to images instead."""
    return re.sub(r"<script\b[^>]*>.*?</script>\s*", "", html, flags=re.S | re.I)


def export_notebooks() -> str:
    out = SITE_DIR / "notebooks"
    out.mkdir(parents=True, exist_ok=True)
    exporter = HTMLExporter(template_name="lab")
    items = []
    for i, (fname, (title, blurb)) in enumerate(NOTEBOOKS.items(), 1):
        nb = nbformat.read(ROOT / "notebooks" / fname, as_version=4)
        html, _ = exporter.from_notebook_node(nb)
        html = strip_notebook_scripts(html)
        html = re.sub(r"(<body[^>]*>)", lambda m: m.group(1) + BACK_BAR, html, count=1)
        html = html.replace("<head>", "<head>" + NOINDEX + BACKBAR_CSS, 1)
        # Let the shared bar run edge to edge: move the notebook template's page margin onto its content
        html = html.replace(
            "</head>",
            "<style>body.jp-Notebook{margin:0;padding:0}body.jp-Notebook>main{padding:10px 18px}</style></head>",
            1,
        )
        (out / (Path(fname).stem + ".html")).write_text(html, encoding="utf-8")
        items.append(
            f'  <li><a href="notebooks/{Path(fname).stem}.html"><span class="num">{i}</span>'
            f'<span class="nbtitle">{title}</span></a><span class="blurb">{blurb}</span></li>'
        )
    return "\n".join(items)


# ------------------------------------------------------------ presentation
def _size(path: Path) -> str:
    kb = path.stat().st_size / 1024
    return f"{kb / 1024:.1f} MB" if kb >= 1024 else f"{kb:.0f} KB"


DECK_TITLE = "can you predict how long people live"


def _first_slide_text(path: Path) -> str:
    """The first slide's text of an exported deck, lower-cased, for checking that a
    file in presentation/ really is this project's deck."""
    import re
    import zipfile

    suffix = path.suffix.lower()
    try:
        if suffix == ".pdf":
            import pymupdf

            with pymupdf.open(path) as doc:
                return doc[0].get_text().lower() if len(doc) else ""
        if suffix == ".pptx":
            with zipfile.ZipFile(path) as z:
                return " ".join(re.findall(r"<a:t>([^<]*)", z.read("ppt/slides/slide1.xml").decode("utf-8"))).lower()
        if suffix == ".html":
            return path.read_text(encoding="utf-8", errors="ignore")[:3_000_000].lower()
    except Exception:  # unreadable or not a deck: treated as not ours
        return ""
    return ""


def _presentation_source(name: str):
    """The exported file to publish under `name`: the NEWEST file of that type in
    presentation/ whose first slide carries this deck's title, whatever it is called.

    Newest wins so a fresh export ("Can You Predict How Long People Live.pdf") always
    replaces an older copy, and the title check stops another project's deck (a
    meat-prices .pptx once slipped in under this project's name) from being
    published. Files that fail the check are named in the build output."""
    suffix = Path(name).suffix.lower()
    if suffix == ".zip":  # made by slides_from_pdf, always under the exact name
        exact = PRESENTATION_DIR / name
        return exact if exact.exists() else None
    candidates = sorted(
        (f for f in PRESENTATION_DIR.glob("*") if f.is_file() and f.suffix.lower() == suffix),
        key=lambda f: f.stat().st_mtime,
        reverse=True,
    )
    for f in candidates:
        text = " ".join(_first_slide_text(f).replace("\u2019", "'").split())
        if DECK_TITLE in text:
            return f
        print(f"  skipped presentation/{f.name}: its first slide is not this project's deck")
    return None


def slides_from_pdf() -> None:
    """Make the slide-images zip and cover thumbnail from the exported PDF.

    The Slides export menu offers PDF, PowerPoint and HTML but no images, so each PDF
    page is drawn as a PNG here with PyMuPDF. Skipped when there is no PDF, or the zip
    is already newer than it."""
    pdf = _presentation_source("life-expectancy-story.pdf")
    zip_path = PRESENTATION_DIR / "life-expectancy-story-slides.zip"
    if pdf is None or (zip_path.exists() and zip_path.stat().st_mtime >= pdf.stat().st_mtime):
        return
    import zipfile

    import pymupdf

    with pymupdf.open(pdf) as doc, zipfile.ZipFile(zip_path, "w", zipfile.ZIP_STORED) as z:
        for i, page in enumerate(doc, start=1):
            zoom = SLIDE_WIDTH / page.rect.width
            z.writestr(
                f"life-expectancy-story-slide-{i:02d}.png",
                page.get_pixmap(matrix=pymupdf.Matrix(zoom, zoom)).tobytes("png"),
            )
            if i == 1:
                thumb = 800 / page.rect.width
                page.get_pixmap(matrix=pymupdf.Matrix(thumb, thumb)).save(PRESENTATION_DIR / "cover.png")
        n = len(doc)
    print(f"  made {zip_path.name} and cover.png from the PDF ({n} slides)")


def presentation_html() -> str:
    """Copy the exported presentation files to the site and return the page section.
    Returns "" (and the section is left out) when nothing has been exported yet."""
    if not PRESENTATION_DIR.exists():
        return ""
    slides_from_pdf()
    sources = {f: _presentation_source(f) for f in PRESENTATION_FILES}
    found = {f: v for f, v in PRESENTATION_FILES.items() if sources[f] is not None}
    out = SITE_DIR / "presentation"
    if not found:
        # Remove files left from an earlier build, so a stale or wrong deck is never
        # still served after its exports are taken away (2026-12-19).
        if out.exists():
            shutil.rmtree(out)
            print("  removed old presentation files from the site")
        print("  no exported presentation files in presentation/; section left out")
        return ""
    out.mkdir(parents=True, exist_ok=True)
    for f in found:
        shutil.copy2(sources[f], out / f)
        print(f"  {sources[f].name} -> presentation/{f} ({_size(sources[f])})")
    cover = ""
    if (PRESENTATION_DIR / "cover.png").exists():
        shutil.copy2(PRESENTATION_DIR / "cover.png", out / "cover.png")
        cover = "presentation/cover.png"
    n_slides = 16
    if "life-expectancy-story-slides.zip" in found:
        import zipfile

        with zipfile.ZipFile(PRESENTATION_DIR / "life-expectancy-story-slides.zip") as z:
            n_slides = sum(n.lower().endswith(".png") for n in z.namelist()) or n_slides
    view = (
        "presentation/life-expectancy-story.html"
        if "life-expectancy-story.html" in found
        else "presentation/life-expectancy-story.pdf"
        if "life-expectancy-story.pdf" in found
        else ""
    )
    thumb = (
        (
            f'<a class="deck-thumb" href="{view or cover}"><img src="{cover}" '
            f'alt="Cover slide: Can you predict how long people live?"><span>{n_slides} slides</span></a>'
        )
        if cover
        else ""
    )
    view_btn = (
        f'<a class="btn primary" href="{view}" target="_blank" rel="noopener">View the presentation</a>' if view else ""
    )
    tiles = "\n".join(
        f'<a class="dl" href="presentation/{f}" download><span class="ext">{f.rsplit(".", 1)[1].upper()}</span>'
        f"<span><b>{label}</b><small>{note} · {_size(sources[f])}</small></span></a>"
        for f, (label, note) in found.items()
    )
    return f"""<h2 id="presentation">The story, as a presentation</h2>
<div class="deck">
  {thumb}
  <div>
    <p class="note" style="margin-top:0">The whole project told as a {n_slides}-slide story, with speaker notes: the question, the data's
    hidden problems, the honest test, what drives the predictions, where the model fails and why, whether it is fair, what didn't help,
    and what would. The same numbers and charts as the notebooks.</p>
    {view_btn}
    <div class="dls">
{tiles}
    </div>
  </div>
</div>"""


def _doc_link(m: re.Match) -> str:
    """A link from one document to another: published documents go to their page here;
    the rest (task list, security, guides) go to the file on GitHub, so no link breaks."""
    name, anchor = m.group(1), m.group(2) or ""
    if f"{name}.md" in DOC_PAGES:
        return f'href="{name}.html{anchor}"'
    return f'href="{GITHUB}/blob/master/docs/{name}.md{anchor}"'


def export_docs() -> None:
    out = SITE_DIR / "docs"
    out.mkdir(parents=True, exist_ok=True)
    md = mistune.create_markdown(plugins=["table", "strikethrough"])
    for fname, title in DOC_PAGES.items():
        body = md((ROOT / "docs" / fname).read_text(encoding="utf-8"))
        body = re.sub(r'href="([^":#/]+)\.md(#[^"]*)?"', _doc_link, body)
        page = DOC_PAGE.format(noindex=NOINDEX, backbar_css=BACKBAR_CSS, back=BACK_BAR, title=title, body=body)
        (out / (Path(fname).stem + ".html")).write_text(page, encoding="utf-8")


# ------------------------------------------------------------------- main
def main() -> None:
    meta = json.loads((ROOT / "model" / "metadata.json").read_text(encoding="utf-8"))
    diag = json.loads((ROOT / "model" / "diagnostics.json").read_text(encoding="utf-8"))
    clean = pd.read_csv(ROOT / "data" / "clean_data.csv", usecols=["Year"])
    tuning = json.loads((ROOT / "model" / "tuning_results.json").read_text(encoding="utf-8"))
    leak = json.loads((ROOT / "model" / "leak_check.json").read_text(encoding="utf-8"))
    fair = json.loads((ROOT / "model" / "fairness_check.json").read_text(encoding="utf-8"))
    fc = fair["corrected_labels"]
    cal = json.loads((ROOT / "model" / "interval_calibration.json").read_text(encoding="utf-8"))
    cal_c = cal["evaluation"]["C_per_group"]
    shr = json.loads((ROOT / "model" / "shrinkage_check.json").read_text(encoding="utf-8"))
    od = json.loads((ROOT / "model" / "outside_data_check.json").read_text(encoding="utf-8"))
    odv, odb = od["variants"], od["paired_bootstrap_vs_base"]
    g = diag["group_cv"]
    sd = dict(showdown(diag))
    conc = g["hard_cases"]["concentration"]

    SITE_DIR.mkdir(parents=True, exist_ok=True)
    facts = page_facts()
    make_charts(diag, facts)
    make_fairness_chart(fair)
    make_shrinkage_chart(shr)

    today = date.today()
    ms_rows = read_milestones()
    values = {
        "n_tests": facts["n_tests"],
        "zeros_pct_expenditure": f"{facts['zeros_pct_expenditure']:,}",
        "heavy_conflict_years": facts["heavy_conflict_years"],
        "hardest_country": htmllib.escape(facts["hardest_country"]),
        "hardest_empty_word": facts["hardest_empty_word"],
        "years": f"{int(clean['Year'].min())} to {int(clean['Year'].max())}",
        "n_rows": f"{meta['n_rows']:,}",
        "n_countries": str(g["n_groups"]),
        "r2_random": f"{meta['test_r2']:.2f}",
        "r2_group": f"{g['group']['r2_mean']:.2f}",
        "miss_random": f"{g['random']['oof_mae']:.2f}",
        "miss_group": f"{g['group']['oof_mae']:.2f}",
        "miss_group_1": f"{g['group']['oof_mae']:.1f}",
        "miss_random_1": f"{g['random']['oof_mae']:.1f}",
        "cover_random": f"{diag['calibration']['empirical_coverage_pct']:.0f}",
        "cover_group": f"{g['interval_unseen']['coverage_pct']:.0f}",
        "hiv_share": f"{meta['feature_importances']['HIV_AIDS'] * 100:.0f}",
        "top_country": g["per_group_error"][0]["group"],
        "top_country_miss": f"{g['per_group_error'][0]['mean_abs_error']:.1f}",
        "top10_share": f"{conc['share_of_total_error_pct']:.0f}",
        "tuned_r2": f"{tuning['best_test_r2']:.3f}",
        "default_r2": f"{tuning['default_test_r2']:.3f}",
        "sd_rf": f"{sd['Random Forest (deployed)']:.3f}",
        "sd_gb": f"{sd['Gradient Boosting']:.3f}",
        "sd_hgb": f"{sd['Hist Gradient Boosting']:.3f}",
        "sd_lin": f"{sd['Linear Regression']:.3f}",
        "leak_old_group": f"{leak['A_old']['group_cv_r2']:.3f}",
        "leak_new_group": f"{leak['D_new']['group_cv_r2']:.3f}",
        "leak_rows": str(leak["target_rows_changed_by_old_clipping"]),
        "fair_dev_mae": f"{fc['groups']['Developed']['mae']:.2f}",
        "fair_dvg_mae": f"{fc['groups']['Developing']['mae']:.2f}",
        "fair_gap": f"{fc['mae_gap_years']:.1f}",
        "fair_ci_lo": f"{fc['mae_gap_95ci'][0]:.1f}",
        "fair_ci_hi": f"{fc['mae_gap_95ci'][1]:.1f}",
        "fair_cov_dev": f"{fc['groups']['Developed']['interval_coverage_pct']:.0f}",
        "fair_cov_dvg": f"{fc['groups']['Developing']['interval_coverage_pct']:.0f}",
        "cal_factor_dvg": f"{(cal['factors_fitted_on_all']['Developing'] - 1) * 100:.0f}",
        "cal_cov_dev": f"{cal_c['Developed']['coverage_pct']:.0f}",
        "cal_cov_dvg": f"{cal_c['Developing']['coverage_pct']:.1f}",
        "shr_slope": f"{shr['A_raw']['calibration_slope']:.2f}",
        "shr_low": f"{-shr['A_raw']['bias_lowest_10pct']:.1f}",
        "shr_mae_raw": f"{shr['A_raw']['mae']:.2f}",
        "shr_mae_lin": f"{shr['B_linear']['mae']:.2f}",
        "shr_mae_iso": f"{shr['C_isotonic']['mae']:.2f}",
        "od_base": f"{odv['base']['oof_mae']:.2f}",
        "od_conflict": f"{odb['+conflict']['mean_change_years']:+.3f}",
        "od_epidemic": f"{odb['+epidemic']['mean_change_years']:+.3f}",
        "od_reporting": f"{odb['+reporting']['mean_change_years']:+.3f}",
        "od_hard_base": f"{odv['base']['mae_hardest_18_of_base']:.2f}",
        "od_hard_conflict": f"{odv['+conflict']['mae_hardest_18_of_base']:.2f}",
        "od_gap_reporting": f"{odv['+reporting']['fairness_gap']:.2f}",
        "milestone_line": htmllib.escape(milestone_line(ms_rows)),
        "milestones": milestones_table(ms_rows),
        "github": GITHUB,
        "notebooks": export_notebooks(),
        "presentation": presentation_html(),
        "backbar_css": BACKBAR_CSS,
        "back": BACK_BAR,
        "built": f"{today.strftime('%B')} {today.day}, {today.year}",
    }
    template = Template((ROOT / "site_build" / "site_template.html").read_text(encoding="utf-8"))
    (SITE_DIR / "index.html").write_text(template.substitute(values), encoding="utf-8")
    export_docs()
    # Safety check: every generated page must carry the shared back bar.
    pages = [SITE_DIR / "index.html", *(SITE_DIR / "notebooks").glob("*.html"), *(SITE_DIR / "docs").glob("*.html")]
    # (presentation/*.html is the exported deck itself, which carries no back bar; it is not a page of the site)
    missing = [
        str(f)
        for f in pages
        if "sx-backbar" not in f.read_text(encoding="utf-8")
        or "/scott/backbar.css" not in f.read_text(encoding="utf-8")
        or "/scott/favicon-32.png" not in f.read_text(encoding="utf-8")
    ]
    if missing:
        raise SystemExit("Back bar or favicons missing from: " + ", ".join(missing))
    print(f"Site written to {SITE_DIR} ({len(pages)} pages, back bar and favicons verified)")


if __name__ == "__main__":
    main()
