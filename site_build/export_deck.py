"""
Make the presentation's three exports from the deck source, without the Claude
Slides Export menu (milestone 26 follow-up, 2026-12-19).

    python -m site_build.export_deck

Reads presentation/deck_source/ (the deck's own slide files, kept in step with the
Claude Slides artifact) and the charts in docs/presentation_charts/, and writes into
presentation/:

  Can You Predict How Long People Live.pdf    one page per slide, real text
  Can You Predict How Long People Live.pptx   each slide as a picture, with its
                                              title as real text and its speaker notes
  Can You Predict How Long People Live.html   one file, works offline; arrow keys
                                              or the buttons move between slides

Then `python -m site_build.build_site` publishes them as usual (and makes the slide
images and cover from the PDF).

Why this exists: the official Export menu is in the Claude Slides page and only a
person can click it. These exports are drawn from the same source with the same
fonts (bundled in presentation/deck_source/fonts/, SIL Open Font License), so they
look the same; the one difference is that the PowerPoint's slides are pictures, not
editable text. The official export is still fine to use: the build takes whichever
file of each type is newest.

Needs: pip install playwright python-pptx  and once:  python -m playwright install chromium
"""
import base64
import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SRC = ROOT / "presentation" / "deck_source"
FONTS = SRC / "fonts"
OUT = ROOT / "presentation"
NAME = "Can You Predict How Long People Live"


def datauri(p, mime):
    return f"data:{mime};base64," + base64.b64encode(Path(p).read_bytes()).decode()


def build_pages(work: Path):
    """Write print.html (for the PDF and pictures) and viewer.html (the HTML export)."""
    OUTDIR = work
    idx = json.loads((SRC / "deck.json").read_text(encoding="utf-8"))
    blob = json.loads((SRC / "BLOB_MAP.json").read_text(encoding="utf-8"))
    idx = json.loads((SRC / "deck.json").read_text(encoding="utf-8"))
    blob = json.loads((SRC / "BLOB_MAP.json").read_text(encoding="utf-8"))

    def datauri(p, mime):
        return f"data:{mime};base64," + base64.b64encode(Path(p).read_bytes()).decode()

    fontcss = f"""
    @font-face {{ font-family: 'Libre Baskerville'; font-weight: 400; src: url({datauri(FONTS/'libre-baskerville-latin-400-normal.woff2','font/woff2')}) format('woff2'); }}
    @font-face {{ font-family: 'Libre Baskerville'; font-weight: 700; src: url({datauri(FONTS/'libre-baskerville-latin-700-normal.woff2','font/woff2')}) format('woff2'); }}
    @font-face {{ font-family: 'Public Sans'; font-weight: 100 900; src: url({datauri(FONTS/'public-sans-latin-wght-normal.woff2','font/woff2')}) format('woff2'); }}
    """
    base = """* { margin: 0; box-sizing: border-box; }
    h1 { font-size: 96px; font-weight: 600 } h2 { font-size: 64px; font-weight: 600 } h3 { font-size: 44px; font-weight: 600 }
    table { border-collapse: separate; border-spacing: 0; border: solid #0003; border-width: 2px 0 0 2px }
    th, td { padding: .35em .6em; text-align: left; border: solid #0003; border-width: 0 2px 2px 0 }
    section { width: 1920px; height: 1080px; overflow: hidden; position: relative; isolation: isolate; }
    section > img:first-child { z-index: -1; }
    aside { display: none !important; }
    """
    deck_css = (SRC / "deck.css").read_text(encoding="utf-8")
    slides, notes, titles = [], [], []
    for sid in idx["order"]:
        h = (SRC / "slides" / f"{sid}.html").read_text(encoding="utf-8")
        for addr, path in blob.items():
            if addr.startswith("/_blob/"):
                h = h.replace(addr, datauri(ROOT / path, "image/png"))
        m = re.search(r"<aside>(.*?)</aside>", h, re.S)
        notes.append(m.group(1).strip() if m else "")
        t = re.search(r"<h[12][^>]*>(.*?)</h[12]>", h, re.S)
        titles.append(re.sub(r"<[^>]+>", "", t.group(1)).strip() if t else sid)
        slides.append(h)
    
    title = idx["title"]
    head = f'<meta charset="utf-8"><meta name="robots" content="noindex, nofollow"><title>{title}</title>'
    # 1. Print page: one section per PDF page.
    print_html = f"""<!doctype html><html><head>{head}<style>{fontcss}{base}{deck_css}
    @page {{ size: 1920px 1080px; margin: 0; }} section {{ break-after: page; }}</style></head><body>{''.join(slides)}</body></html>"""
    (OUTDIR / "print.html").write_text(print_html, encoding="utf-8")
    # 2. Viewer: one file, one slide at a time, arrow keys / buttons, scaled to the window.
    pgrules = "".join(f'#stage > section:nth-child({i}) .pg::before {{ content: "{i}"; }}' for i in range(1, len(slides) + 1))
    viewer = f"""<!doctype html><html lang="en"><head>{head}<meta name="viewport" content="width=device-width,initial-scale=1">
    <style>{fontcss}{base}{deck_css}
    html,body {{ background:#1F1B18; height:100%; overflow:hidden; }}
    #stage {{ position:absolute; left:50%; top:50%; width:1920px; height:1080px; transform-origin:0 0; }}
    #stage > section {{ position:absolute; left:0; top:0; display:none; }}
    #stage > section.on {{ display:flex; }}
    {pgrules}
    #bar {{ position:fixed; bottom:12px; left:50%; transform:translateX(-50%); display:flex; gap:12px; align-items:center;
      font:15px/1 Arial,sans-serif; color:#D9D1C9; background:#00000099; padding:8px 14px; border-radius:999px; z-index:9; }}
    #bar button {{ font:inherit; color:inherit; background:none; border:1px solid #D9D1C9; border-radius:999px; padding:6px 12px; cursor:pointer; }}
    </style></head><body><div id="stage">{''.join(slides)}</div>
    <div id="bar"><button id="prev" aria-label="Previous slide">&larr;</button><span id="pos"></span><button id="next" aria-label="Next slide">&rarr;</button></div>
    <script>
    const s=[...document.querySelectorAll('#stage > section')],st=document.getElementById('stage');let i=0;
    function fit(){{const k=Math.min(innerWidth/1920,innerHeight/1080);st.style.transform=`scale(${{k}}) translate(-50%,-50%)`;st.style.transformOrigin='0 0';st.style.left='50%';st.style.top='50%';
    st.style.transform=`translate(-50%,-50%) scale(${{k}})`;st.style.transformOrigin='center center';}}
    function show(n){{i=Math.max(0,Math.min(s.length-1,n));s.forEach((e,j)=>e.classList.toggle('on',j===i));document.getElementById('pos').textContent=`${{i+1}} / ${{s.length}}`;history.replaceState(null,'','#slide-'+(i+1));}}
    addEventListener('resize',fit);addEventListener('keydown',e=>{{if(['ArrowRight','PageDown',' '].includes(e.key))show(i+1);if(['ArrowLeft','PageUp'].includes(e.key))show(i-1);if(e.key==='Home')show(0);if(e.key==='End')show(s.length-1);}});
    document.getElementById('prev').onclick=()=>show(i-1);document.getElementById('next').onclick=()=>show(i+1);
    fit();show((parseInt((location.hash.match(/\\d+/)||[1])[0])||1)-1);
    </script></body></html>"""
    (OUTDIR / "viewer.html").write_text(viewer, encoding="utf-8")
    return slides, titles, notes


def render(work: Path, n: int):
    from playwright.sync_api import sync_playwright
    with sync_playwright() as pw:
        browser = pw.chromium.launch()
        page = browser.new_page(viewport={"width": 1920, "height": 1080})
        page.goto((work / "print.html").as_uri())
        page.evaluate("document.fonts.ready")
        page.wait_for_timeout(500)
        for i in range(n):
            page.locator("body > section").nth(i).screenshot(path=str(work / f"slide-{i + 1:02d}.png"))
        page.pdf(path=str(OUT / f"{NAME}.pdf"), width="1920px", height="1080px", print_background=True,
                 margin={"top": "0", "right": "0", "bottom": "0", "left": "0"})
        browser.close()


def make_pptx(work: Path, titles, notes):
    from pptx import Presentation
    from pptx.util import Emu
    prs = Presentation()
    prs.slide_width, prs.slide_height = Emu(12192000), Emu(6858000)
    for i, (title, note) in enumerate(zip(titles, notes), start=1):
        s = prs.slides.add_slide(prs.slide_layouts[5])  # Title Only: title stays real text
        s.shapes.title.text = title
        pic = s.shapes.add_picture(str(work / f"slide-{i:02d}.png"), 0, 0, prs.slide_width, prs.slide_height)
        pic.name = f"Slide {i}"
        pic._element.nvPicPr.cNvPr.set("descr", title)
        s.notes_slide.notes_text_frame.text = note
    prs.core_properties.title = "Can You Predict How Long People Live?"
    prs.save(OUT / f"{NAME}.pptx")


def main():
    import tempfile
    with tempfile.TemporaryDirectory() as tmp:
        work = Path(tmp)
        slides, titles, notes = build_pages(work)
        render(work, len(slides))
        make_pptx(work, titles, notes)
        (OUT / f"{NAME}.html").write_text((work / "viewer.html").read_text(encoding="utf-8"), encoding="utf-8")
    print(f"Wrote {len(slides)} slides to presentation/ as PDF, PowerPoint and HTML")


if __name__ == "__main__":
    main()
