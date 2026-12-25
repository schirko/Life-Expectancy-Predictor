"""The project-page build writes only inside its own folder and produces
complete pages (milestones 15, 17 and the 2026-11-16 ownership rule)."""
import os
import re
import subprocess
import sys

import pytest


def run_build(root, site_dir):
    env = dict(os.environ, SITE_DIR=str(site_dir))
    return subprocess.run([sys.executable, "-m", "site_build.build_site"], cwd=root, env=env,
                          capture_output=True, text=True, timeout=300)


def test_refuses_to_write_the_portfolio_root(root, tmp_path):
    result = run_build(root, tmp_path / "scott")
    assert result.returncode != 0
    assert "portfolio root" in (result.stdout + result.stderr)


def test_builds_all_pages_with_back_bar_and_noindex(root, tmp_path):
    pytest.importorskip("nbconvert")
    pytest.importorskip("mistune")
    pytest.importorskip("matplotlib")
    site = tmp_path / "life-expectancy"
    result = run_build(root, site)
    assert result.returncode == 0, result.stderr
    pages = [site / "index.html", site / "docs" / "FINDINGS.html", site / "docs" / "DOCUMENTATION.html",
             site / "notebooks" / "Life_Expectancy_Claude.html"]
    for page in pages:
        html = page.read_text(encoding="utf-8")
        assert "sx-backbar" in html and "/scott/backbar.css" in html, page
        assert 'content="noindex, nofollow"' in html, page
    index = (site / "index.html").read_text(encoding="utf-8")
    assert '<p class="ms-line"><a href="#milestones">' in index
    assert '<h2 id="milestones">' in index and index.count("<tr><td>") >= 27
    index = pages[0].read_text(encoding="utf-8")
    assert "${" not in re.sub(r"<!--.*?-->", "", index, flags=re.S)  # every placeholder was filled
    assert "streamlit" not in index.lower()
    for img in ["two_scores.png", "importance.png", "hardest.png", "showdown.png", "fairness.png", "shrinkage.png"]:
        assert (site / "images" / img).exists(), img

    # Security checklist S24/S40 (2026-12-22): no page loads a script, font or stylesheet
    # from another site, and the notebook pages carry no scripts at all.
    outside = re.compile(r'<(?:script|link)\b[^>]*(?:src|href)="https?://(?!github\.com|schirko\.com)', re.I)
    for page in site.rglob("*.html"):
        if page.parent.name == "presentation":
            continue  # the deck viewer is a single self-contained file, checked below
        html = page.read_text(encoding="utf-8")
        assert not outside.search(html), page
        assert "fonts.googleapis" not in html, page
    for page in (site / "notebooks").glob("*.html"):
        assert "<script" not in page.read_text(encoding="utf-8").lower(), page
    # Links between documents: a relative link must point at a page that was built
    # (documents that aren't published link to GitHub instead; 2026-12-22).
    for page in (site / "docs").glob("*.html"):
        for target in re.findall(r'href="([^":#/]+\.html)', page.read_text(encoding="utf-8")):
            assert (page.parent / target).exists(), (page.name, target)
    for font in ["inter-latin-400-normal.woff2", "space-grotesk-latin-700-normal.woff2"]:
        assert (site / "fonts" / font).exists(), font


def test_presentation_section_only_when_exported(root, tmp_path, monkeypatch):
    """The presentation section (milestone 24) appears only when exports exist in
    presentation/, and the PDF is turned into slide images and a cover."""
    pytest.importorskip("pymupdf")
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    from matplotlib.backends.backend_pdf import PdfPages
    from site_build import build_site as bs

    pres = tmp_path / "presentation"
    pres.mkdir()
    monkeypatch.setattr(bs, "PRESENTATION_DIR", pres)
    monkeypatch.setattr(bs, "SITE_DIR", tmp_path / "life-expectancy")
    bs.SITE_DIR.mkdir()
    assert bs.presentation_html() == ""          # nothing exported: section left out

    def make_pdf(path, title):
        with PdfPages(path) as pdf:
            for i in range(2):
                fig = plt.figure(figsize=(16, 9)); fig.text(0.1, 0.5, title if i == 0 else "slide 2")
                pdf.savefig(fig); plt.close(fig)

    make_pdf(pres / "Why Does Meat Cost So Much Now.pdf", "Why does meat cost so much now?")
    stale = bs.SITE_DIR / "presentation"
    stale.mkdir()
    (stale / "life-expectancy-story.pptx").write_text("old")
    assert bs.presentation_html() == ""          # another project's deck is never published
    assert not stale.exists()                    # and files left from an earlier build are removed

    make_pdf(pres / "Any Name.pdf", "Can you predict how long people live?")
    html = bs.presentation_html()
    assert (pres / "life-expectancy-story-slides.zip").exists() and (pres / "cover.png").exists()
    assert (bs.SITE_DIR / "presentation" / "life-expectancy-story.pdf").exists()
    assert "2-slide story" in html and 'class="dl"' in html and "deck-thumb" in html


def test_deck_source_builds_every_slide(tmp_path):
    """site_build/export_deck.py turns the deck source into one section per slide, in
    deck order, each with a title and speaker notes (no browser needed for this part)."""
    import json
    from site_build import export_deck
    order = json.loads((export_deck.SRC / "deck.json").read_text(encoding="utf-8"))["order"]
    slides, titles, notes = export_deck.build_pages(tmp_path)
    assert len(slides) == len(order) and all(titles) and all(notes)
    assert titles[0].lower().startswith("can you predict how long people live")
    page = (tmp_path / "viewer.html").read_text(encoding="utf-8")
    assert "/_blob/" not in page and 'name="robots" content="noindex' in page


def test_milestone_line_and_table_come_from_the_milestones_file(root, tmp_path):
    """The line under the page title and the Milestones table are read from
    docs/Site-Milestones.md at every build (asked for by the portfolio project, 2026-12-24)."""
    from site_build.build_site import milestone_line, read_milestones
    rows = read_milestones()
    assert [r["n"] for r in rows] == list(range(1, len(rows) + 1))
    line = milestone_line(rows)
    if all(r["status"] == "Done" for r in rows):
        assert line.startswith(f"All {len(rows)} milestones done · last: {rows[-1]['name']}")
    # A project still under way names the first milestone that isn't done.
    under_way = [dict(r) for r in rows]
    under_way[-1]["status"] = "In Progress"
    assert milestone_line(under_way) == f"Milestone {len(rows)} of {len(rows)} · {rows[-1]['name']} (in progress)"
