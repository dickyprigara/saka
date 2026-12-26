#!/usr/bin/env python3
"""Build a Saka document: HTML -> PDF + page images, then check it.
Usage: build.py my-doc.html --out My_Document.pdf [--max-pages N] [--pptx] [--docx] [--terms terms.txt]
One-page reports and resumes are fitted to their page limit automatically.
--pptx   also writes an editable PowerPoint file (slides only)
--docx   also writes a plain Word file (resume only)
--terms  compares a resume with the words of a job post, one term per line"""
import argparse, base64, glob, json, re, shutil, subprocess, sys
from html import unescape
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import ats, chart

SKILL = Path(__file__).resolve().parent.parent
REQUIRED = {"case-study": ["facts", "summary", "problem", "decisions", "solution", "results", "learned", "next", "sources"],
            "prd": ["facts", "summary", "problem", "users", "goals", "flow", "requirements", "metrics", "risks", "rollout", "questions"],
            "slides": ["summary", "decision"],
            "resume": ["contact", "summary", "experience", "skills", "education"],
            "portfolio": ["contact", "overview"],
            "one-pager": ["header", "answer", "numbers", "evidence", "actions", "unknowns"]}
LIMIT = {"case-study": 4, "prd": 6, "slides": 12, "resume": 2, "portfolio": 8, "one-pager": 1}
DECK = []    # what Chromium measured, for the PowerPoint file
ASK = []     # facts only the user can give; the document is still built and shows the gap
LAYOUT = []  # problems Chromium measured on the slides

def inline(html, slides=False):
    # one file per weight: a variable font ends up as shapes in the PDF, which hiring software may not read
    face = lambda f, w: '@font-face{font-family:"Plus Jakarta Sans";font-weight:%s;src:url(data:font/ttf;base64,%s) format("truetype")}\n' % (w, base64.b64encode((SKILL / f"assets/fonts/install/PlusJakartaSans-{f}.ttf").read_bytes()).decode())
    css = (face("Regular", 400) + face("SemiBold", 600) + face("Bold", 700)
           + (SKILL / "assets/saka.css").read_text()
           + ((SKILL / "assets/saka-slides.css").read_text() if slides else ""))
    out, n = re.subn(r'<link[^>]*href="saka\.css"[^>]*>', lambda m: "<style>" + css + "</style>", html)
    if not n: sys.exit('Error: keep <link rel="stylesheet" href="saka.css"> in the document head.')
    return out

GAP = {"en": {"source": "No source given", "status": "No status given", "owner": "No owner yet", "cell": "Not set yet"},
       "id": {"source": "Sumber belum ada", "status": "Status belum ada", "owner": "Belum ada penanggung jawab", "cell": "Belum ditentukan"}}

def plain(html): return " ".join(unescape(re.sub(r"<[^>]+>", " ", html)).split())

def fill_gaps(raw):
    """A missing source, status or owner doesn't stop the build: note a question and show the gap in the document."""
    word = GAP["id" if re.search(r'<html[^>]*lang="id"', raw) else "en"]; tag = lambda k: f'<span class="status">{word[k]}</span>'
    def key(m):
        k = m.group(0)
        if re.search(r'class="status[^>]*>\s*\w', k) or re.search(r'class="source">\s*(<a |[^<\s])', k): return k
        ASK.append(f'Where does the number "{plain(re.search(r"<b>(.*?)</b>", k, re.S).group(1))}" come from?')
        return re.sub(r'<p class="source">\s*</p>', "", k)[:-6] + f'<p class="source">{word["source"]}</p></div>'
    raw = re.sub(r'<div class="key">.*?</div>', key, raw, flags=re.S)
    def outcomes(m):
        def li(x):
            if 'class="status' in x.group(0): return x.group(0)
            ASK.append(f'How do you know this result: "{plain(x.group(1))[:60]}"? (measured, estimated, seen, made, or not known)')
            return f"<li>{x.group(1)}{tag('status')}</li>"
        return re.sub(r"<li>(.*?)</li>", li, m.group(0), flags=re.S)
    raw = re.sub(r'<ul class="outcomes">.*?</ul>', outcomes, raw, flags=re.S)
    def table(m):
        sec = m.group(0); name = m.group(1); heads = [plain(h) for h in re.findall(r"<th[^>]*>(.*?)</th>", sec, re.S)]
        def row(r):
            cells = re.findall(r"<td[^>]*>.*?</td>", r.group(0), re.S); out = r.group(0)
            for i, c in enumerate(cells):
                if plain(c): continue
                h = heads[i] if i < len(heads) else "this"
                kind = "status" if h.lower() == "status" else "owner" if h.lower() in ("owner", "penanggung jawab") else "source" if h.lower() in ("source", "sumber") else "cell"
                ASK.append((f'Who will take care of "{plain(cells[0])[:80]}"?' if kind == "owner" else f'{h}: what should it say for "{plain(cells[0])[:80]}"?')); out = out.replace(c, re.sub(r"(<td[^>]*>).*", lambda q: q.group(1), c, flags=re.S) + tag(kind) + "</td>", 1)
            return out
        return re.sub(r"<tr[^>]*>\s*<td.*?</tr>", row, sec, flags=re.S)
    return re.sub(r'<section[^>]*data-section="(actions|questions|results|metrics|requirements|risks)".*?</section>', table, raw, flags=re.S)

def draw_charts(raw):
    """Replace every chart spec with its drawing. Returns the page and any problems."""
    bad = []
    def one(m):
        try:
            spec = json.loads(m.group(1)); drawn = chart.figure(spec)
            if not spec.get("source"): ASK.append(f'Where do the numbers in the chart "{spec.get("title", "")}" come from?')
            return drawn
        except json.JSONDecodeError as e: bad.append(f"chart: the JSON can't be read ({e.msg}, line {e.lineno})")
        except chart.ChartError as e: bad.append(f"chart: {e}")
        return "<p>[chart not drawn]</p>"
    for m in re.finditer(r'<svg[^>]*data-saka-spec="([^"]*)".*?</svg>', raw, re.S):  # a drawing pasted by hand
        try: same = chart.svg(json.loads(unescape(m.group(1)))) == m.group(0)
        except ValueError: same = False
        if not same: bad.append("chart: a pasted drawing no longer matches its numbers; use a data-chart block")
    body = re.sub(r"<!--.*?-->", "", raw, flags=re.S)
    if re.search(r'class="(bars|track|fill)\b', body): bad.append("chart: bars drawn by hand; use a data-chart block")
    return re.sub(r'<script type="application/json" data-chart>(.*?)</script>', one, body, flags=re.S), bad

MEASURE = """() => [...document.querySelectorAll('.slide')].flatMap((s, i) => {
  const out = [], box = s.getBoundingClientRect(), n = i + 1;
  for (const e of s.querySelectorAll('*')) {
    if (e.closest('.notes') || e.closest('defs')) continue;
    const r = e.getBoundingClientRect(); if (!r.width || !r.height) continue;
    const name = (e.textContent || e.tagName).trim().slice(0, 40);
    if (r.right > box.right - 40 || r.bottom > box.bottom - 30 || r.left < box.left || r.top < box.top) { out.push(`slide ${n}: "${name}" runs off the slide`); break; }
  }
  const w = document.createTreeWalker(s, NodeFilter.SHOW_TEXT); let t;
  while ((t = w.nextNode())) {
    const e = t.parentElement; if (!t.data.trim() || e.closest('.notes')) continue;
    const svg = e.closest('svg'), k = svg ? svg.getBoundingClientRect().width / svg.viewBox.baseVal.width : 1;
    const px = parseFloat(getComputedStyle(e).fontSize) * k;
    if (px < 23.5) { out.push(`slide ${n}: "${t.data.trim().slice(0, 30)}" is ${Math.round(px)}px, below 24px`); break; }
  }
  const b = s.querySelector('.body'); if (b && b.scrollHeight > b.clientHeight + 2) out.push(`slide ${n}: the content is taller than the slide`);
  return out;
})"""

FIT = {"one-pager": 3, "resume": 3}  # how many tighter layouts the type has; text never goes below 9pt

def count_pages(pdf):
    if not shutil.which("pdfinfo"): return 0
    return int(re.search(r"Pages:\s+(\d+)", subprocess.run(["pdfinfo", str(pdf)], capture_output=True, text=True).stdout).group(1))

def fit(html, pdf, kind, limit):
    """Use the roomiest layout that stays inside the page limit."""
    for level in range(FIT.get(kind, 0) + 1):
        engine = to_pdf(html.replace("<html ", f'<html class="fit-{level}" ', 1), pdf)
        if count_pages(pdf) <= limit: break
    return engine, level

def keep_words_whole(html):
    """A line break after a hyphen makes software read "cross-functional" as "crossfunctional"."""
    head, sep, body = html.partition("<body")
    return head + sep + re.sub(r"(>)([^<]+)", lambda m: m.group(1) + re.sub(r"\w+(?:[-/]\w+)+", r'<span class="nb">\g<0></span>', m.group(2)), body)

def to_pdf(html, pdf):
    try:
        from playwright.sync_api import sync_playwright
        with sync_playwright() as p:
            browser = None
            for exe in [None, *sorted(glob.glob("/opt/pw-browsers/chromium-*/chrome-linux*/chrome"))]:
                try: browser = p.chromium.launch(executable_path=exe) if exe else p.chromium.launch(); break
                except Exception: continue
            if browser is None: raise RuntimeError("no Chromium found")
            page = browser.new_page(); page.set_viewport_size({"width": 1920, "height": 1080}); page.set_content(html); page.evaluate("document.fonts.ready")
            LAYOUT.extend(page.evaluate(MEASURE))
            if 'data-type="slides"' in html: import pptx_export; DECK.extend(page.evaluate(pptx_export.MEASURE))
            page.pdf(path=str(pdf), prefer_css_page_size=True, print_background=True, tagged=True); browser.close()
        return "Chromium"
    except Exception as e:
        first = e
    try:
        from weasyprint import HTML
        HTML(string=html).write_pdf(str(pdf)); return "WeasyPrint"
    except ImportError:
        sys.exit(f"Error: no PDF engine ({first}). Run: pip install weasyprint --break-system-packages")

def check_prd(body, warn):
    bad, ids, must = [], [], 0
    sec = re.search(r'data-section="requirements".*?</section>', body, re.S)
    for rid, row in re.findall(r'<tr data-req="([^"]*)">(.*?)</tr>', sec.group(0) if sec else "", re.S):
        ids.append(rid)
        if not re.search(r'class="prio', row): ASK.append(f"{rid}: how important is it? Must, Should or Could")
        acc = re.search(r'<td class="accept">(.*?)</td>', row, re.S)
        if not acc or len(re.sub(r"<[^>]+>", "", acc.group(1)).split()) < 4: ASK.append(f"{rid}: how can someone test that it works?")
        must += 'prio must' in row
    if not ids: bad.append("no requirements found")
    if len(ids) != len(set(ids)): bad.append("two requirements share an ID")
    if ids and must / len(ids) > 0.6: warn.append(f"{must} of {len(ids)} requirements are Must: is everything really essential?")
    goals = re.search(r'data-section="goals".*?</section>', body, re.S)
    if goals and "data-nongoals" not in goals.group(0): bad.append("goals: say what this version will not do")
    qs = re.search(r'data-section="questions".*?</section>', body, re.S)
    for m in re.finditer(r"\b(user-friendly|intuitive|fast|easy to use|simple)\b", unescape(re.sub(r"<[^>]+>", " ", sec.group(0) if sec else "")), re.I):
        warn.append(f'requirement uses a word nobody can test: "{m.group(0)}"')
    return bad

def check_slides(body, warn):
    bad = []; slides = re.findall(r'<section class="slide[^>]*>.*?</section>', body, re.S)
    for i, s in enumerate(slides, 1):
        s = re.sub(r'<aside class="notes">.*?</aside>', "", s, flags=re.S)
        t = re.search(r"<h[12]>(.*?)</h[12]>", s, re.S); title = re.sub(r"<[^>]+>", "", t.group(1)) if t else ""
        if len(title.split()) < 4: bad.append(f"slide {i}: the title must state the point as a sentence")
        words = len(unescape(re.sub(r"<[^>]+>", " ", s)).split())
        if words > 90: bad.append(f"slide {i}: {words} words; move detail to the notes")
        elif words > 65: warn.append(f"slide {i}: {words} words, aim for about 60")
        if len(re.findall(r"data-saka-spec", s)) > 1: bad.append(f"slide {i}: two charts; use one per slide")
        if 'class="numbers"' in s and 'class="source"' not in s: ASK.append(f"Slide {i}: where do the big numbers come from?")
    return bad

def check_resume(body, pdf, warn):
    bad = []
    if re.search(r"<(table|img|svg|canvas)\b", body): bad.append("a resume has no tables, pictures or charts: hiring software may skip them")
    if not re.search(r'href="mailto:[^"]+@', body): bad.append("contact: no email address")
    jobs = re.findall(r'<article class="job">.*?</article>', body, re.S)
    if not jobs: bad.append("experience: no jobs found")
    for j in jobs:
        t = re.search(r"<h3>(.*?)</h3>", j, re.S); name = plain(t.group(1)) if t else "a job"
        d = re.search(r'class="dates">(.*?)</', j, re.S)
        if not d or not re.search(r"(19|20)\d\d", d.group(1)): ASK.append(f"{name}: from which month to which month?")
        if not re.search(r'class="org">\s*[^<\s]', j): ASK.append(f"{name}: at which company?")
        if "<li>" not in j: bad.append(f"{name}: says nothing about the work")
    for li in map(plain, re.findall(r"<li>(.*?)</li>", body, re.S)):
        n = len(li.split())
        if n > 35: warn.append(f"long bullet ({n} words): {li[:50]}...")
        if re.search(r"\d\s?%", li) and not re.search(r"\bfrom\b|\d to \d|\bdari\b|\btarget\b|estimate|perkiraan", li, re.I): warn.append(f"a percentage of what? {li[:60]}...")
    text = plain(body)
    for m in re.finditer(r"date of birth|marital status|religion|tanggal lahir|status pernikahan|\bagama\b|\bNIK\b", text, re.I): warn.append(f'private detail, leave it out: "{m.group(0)}"')
    for m in re.finditer(r"results[- ]oriented|passionate|hard[- ]working|team player|detail[- ]oriented|go-getter", text, re.I): warn.append(f'says nothing a reader can check: "{m.group(0)}"')
    short = ats.short_forms(body)
    if short: warn.append("short forms never written out: " + ", ".join(short) + ". Write out the ones the job post writes out")
    return bad + ats.check(body, pdf, warn)

def check_portfolio(body, warn):
    bad = []; items = re.findall(r'<article class="project"[^>]*>.*?</article>', body, re.S)
    if not items: return ["no projects found"]
    for i, a in enumerate(items, 1):
        t = re.search(r"<h2>(.*?)</h2>", a, re.S); name = plain(t.group(1))[:40] if t else f"project {i}"
        meta = re.search(r'class="meta">(.*?)</p>', a, re.S)
        if not meta or not re.search(r"(19|20)\d\d", meta.group(1)): ASK.append(f"{name}: when was this?")
        if not meta or plain(meta.group(1)).count("•") < 2: ASK.append(f"{name}: where was it, what was your role and when?")
        for part in ("problem", "did", "result"):
            if f'data-part="{part}"' not in a: bad.append(f"{name}: {part} is missing")
    ov = re.search(r'data-section="overview".*?</section>', body, re.S)
    rows = len(re.findall(r"<tr>\s*<td", ov.group(0))) if ov else 0
    if rows != len(items): bad.append(f"overview: {rows} row(s) for {len(items)} project(s)")
    if len(items) > 6 and 'class="part-title"' not in body: warn.append(f"{len(items)} projects: group them, or keep the best six")
    return bad

def check_one_pager(body, warn):
    bad = []
    t = re.search(r"<h1>(.*?)</h1>", body, re.S)
    if not t or len(plain(t.group(1)).split()) < 4: bad.append("the title must state the conclusion as a sentence")
    n = len(plain(re.sub(r"<(head|svg).*?</\1>", "", body, flags=re.S)).split())
    if n > 330 or n < 150: warn.append(f"{n} words, aim for 220 to 320")
    sec = lambda k: (re.search(r'data-section="%s".*?</section>' % k, body, re.S) or [""])[0]
    keys = re.split(r'<div class="key">', sec("numbers"))[1:]
    if not 2 <= len(keys) <= 4: bad.append(f"numbers: {len(keys)} found, use two to four")
    if len(re.findall("data-saka-spec", body)) > 1: bad.append("two charts; use one")
    rows = re.findall(r"<tr>(\s*<td.*?)</tr>", sec("actions"), re.S)
    if not rows: bad.append("actions: none found")
    elif len(rows) > 3: warn.append(f"{len(rows)} actions: which three matter most?")
    return bad

def check(raw, pdf, max_pages):
    bad, warn = [], []
    body = re.sub(r"<!--.*?-->", "", raw, flags=re.S)
    text = unescape(re.sub(r"<[^>]+>", " ", body))
    left = re.findall(r"\[\[.*?\]\]", body)
    if left: bad.append(f"{len(left)} placeholder(s) not filled, first: {left[0]}")
    kind = re.search(r'data-type="([^"]+)"', body)
    for s in REQUIRED.get(kind.group(1) if kind else "", []):
        if f'data-section="{s}"' not in body: bad.append(f"required section missing: {s}")
    # each chart or marked figure is followed by its source
    for m in re.finditer(r"data-figure", body):
        nxt = body.find('class="source"', m.end()); stop = body.find("</section>", m.end())
        if nxt < 0 or (stop >= 0 and nxt > stop): ASK.append("Where does the picture or figure come from?")
    for name in ("results", "metrics"):
        res = re.search(r'data-section="%s".*?</section>' % name, body, re.S)
        if not res: continue
        rows = len(re.findall(r"<tr>\s*<td", res.group(0))); st = len(re.findall(r'class="status', res.group(0)))
        if rows != st: ASK.append(f"{name}: how sure are you of each result? {rows - st} row(s) have no status")
    bad += check_prd(body, warn) if kind and kind.group(1) == "prd" else []
    bad += check_resume(body, pdf, warn) if kind and kind.group(1) == "resume" else []
    bad += check_portfolio(body, warn) if kind and kind.group(1) == "portfolio" else []
    if kind and kind.group(1) == "portfolio":
        for who, t in ats.readings(pdf).items():
            lost = ats.lost_words(body, t)
            if lost: bad.append(f"{who} can't find {len(lost)} word(s): {', '.join(lost[:6])}")
    bad += check_one_pager(body, warn) if kind and kind.group(1) == "one-pager" else []
    slides = bool(kind) and kind.group(1) == "slides"
    bad += check_slides(body, warn) if slides else []
    # paragraphs with a money amount or percentage but no link or source line in the same section
    for sec in [] if kind and kind.group(1) in ("resume", "portfolio") else re.findall(r"<section.*?</section>", body, re.S):
        t = unescape(re.sub(r"<[^>]+>", " ", sec))
        if re.search(r"\d[\d.,]*\s?%|Rp\s?\d|\$\s?\d|\d+\s+(million|juta|billion|miliar)", t) and not re.search(r'class="source"|href=', sec):
            warn.append("numbers without a source in: " + " ".join(t.split())[:70])
    for w in ("leverag", "seamless", "cutting-edge", "game-chang"):
        if w in text.lower(): warn.append(f'plain-language rule: "{w}"')
    if shutil.which("pdfinfo"):
        info = subprocess.run(["pdfinfo", str(pdf)], capture_output=True, text=True).stdout
        n = int(re.search(r"Pages:\s+(\d+)", info).group(1)); print("Pages:", n)
        if n > max_pages:
            over = len(subprocess.run(["pdftotext", "-f", str(max_pages + 1), str(pdf), "-"], capture_output=True, text=True).stdout.split())
            bad.append(f"{n} pages, limit {max_pages}: cut about {over + 10} words" + (", even in the tightest layout" if kind and kind.group(1) in FIT else ""))
        fonts = subprocess.run(["pdffonts", str(pdf)], capture_output=True, text=True).stdout
        if "Jakarta" not in fonts: bad.append("Plus Jakarta Sans is not in the PDF")
        for i in range(1, n + 1):
            words = len(subprocess.run(["pdftotext", "-f", str(i), "-l", str(i), str(pdf), "-"], capture_output=True, text=True).stdout.split())
            if words < 60 and not slides: warn.append(f"page {i} is nearly empty ({words} words)")
    else: warn.append("poppler not found: pages and fonts not checked")
    return bad, warn

def main():
    a = argparse.ArgumentParser(); a.add_argument("html"); a.add_argument("--out", required=True); a.add_argument("--max-pages", type=int); a.add_argument("--pptx", action="store_true"); a.add_argument("--docx", action="store_true"); a.add_argument("--terms")
    a = a.parse_args(); raw = Path(a.html).read_text(encoding="utf-8"); pdf = Path(a.out)
    page, chart_bad = draw_charts(fill_gaps(raw))
    kind = re.search(r'data-type="([^"]+)"', raw); slides = bool(kind) and kind.group(1) == "slides"
    name = kind.group(1) if kind else ""; limit = a.max_pages or LIMIT.get(name, 4)
    engine, level = fit(inline(keep_words_whole(page) if name in ("resume", "portfolio") else page, slides), pdf, name, limit)
    print("Engine:", engine)
    if name in FIT: print("Layout:", ["normal", "tighter spacing", "slightly smaller text", "tightest (text still 9pt or more)"][level])
    if slides:
        notes = [unescape(re.sub(r"<[^>]+>", "", n)).strip() for n in re.findall(r'<aside class="notes">(.*?)</aside>', page, re.S)]
        out = pdf.with_name(pdf.stem + "-notes.txt"); out.write_text("\n\n".join(f"Slide {i}\n{n}" for i, n in enumerate(notes, 1)) + "\n", encoding="utf-8"); print("Notes:", out)
    if shutil.which("pdftoppm"):
        for old in pdf.parent.glob(pdf.stem + "-page-*.png"): old.unlink()
        subprocess.run(["pdftoppm", "-r", "48" if slides else "80", "-png", str(pdf), str(pdf.with_suffix("")) + "-page"], check=True)
        print("Look at:", *sorted(str(p) for p in pdf.parent.glob(pdf.stem + "-page-*.png")), sep="\n  ")
    bad, warn = check(page, pdf, limit)
    left = len(re.findall(r"\[\[.*?\]\]", raw))
    if left and not any("placeholder" in b for b in bad): bad.append(f"{left} placeholder(s) not filled")
    bad = chart_bad + (LAYOUT if slides else []) + bad
    if slides and engine != "Chromium": warn.append("text size and overflow were not measured; look at every slide")
    if a.pptx and not slides: bad.append("--pptx works for slides only")
    elif a.pptx and not DECK: bad.append("--pptx needs Chromium")
    elif a.pptx:
        try:
            import pptx_export; t = re.search(r"<title>(.*?)</title>", raw, re.S)
            pptx_export.write(DECK, str(pdf.with_suffix(".pptx")), unescape(t.group(1)) if t else pdf.stem); print("PowerPoint:", pdf.with_suffix(".pptx"), "\nInstall the font once on each computer that opens it:", SKILL / "assets/fonts/install")
        except ImportError as e: bad.append(f"--pptx needs python-pptx ({e.name} missing): pip install python-pptx")
    if a.docx and name != "resume": bad.append("--docx works for resumes only")
    elif a.docx:
        try:
            t = re.search(r"<title>(.*?)</title>", raw, re.S); word = pdf.with_suffix(".docx")
            lost = ats.docx(raw, str(word), unescape(t.group(1)) if t else pdf.stem); print("Word:", word)
            if lost: bad.append(f"the Word file misses: {', '.join(lost[:6])}")
        except ImportError as e: bad.append(f"--docx needs python-docx ({e.name} missing): pip install python-docx")
    if name == "resume":
        for t in list(ats.readings(pdf).values())[:1]: txt = pdf.with_name(pdf.stem + "-as-software-reads-it.txt"); txt.write_text(t, encoding="utf-8"); print("Software reads:", txt)
    if a.terms:
        found, missing = ats.match(raw, Path(a.terms).read_text(encoding="utf-8").splitlines())
        print(f"Job post words found: {len(found)} of {len(found) + len(missing)}")
        if missing: print("Not in the resume (add only what is true):", ", ".join(missing))
    for w in warn: print("Check by eye:", w)
    for q in dict.fromkeys(ASK): print("ASK THE USER:", q)
    for b in bad: print("FAILED:", b)
    print("Result:", "FAILED" if bad else f"built, {len(dict.fromkeys(ASK))} question(s) for the user" if ASK else "passed"); sys.exit(1 if bad else 0)

if __name__ == "__main__": main()
