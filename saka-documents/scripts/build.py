#!/usr/bin/env python3
"""Build a Saka document: HTML -> PDF + page images, then check it.
Usage: build.py my-doc.html --out My_Document.pdf [--max-pages N]"""
import argparse, base64, glob, json, re, shutil, subprocess, sys
from html import unescape
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import chart

SKILL = Path(__file__).resolve().parent.parent
REQUIRED = {"case-study": ["facts", "summary", "problem", "decisions", "solution", "results", "learned", "next", "sources"],
            "prd": ["facts", "summary", "problem", "users", "goals", "flow", "requirements", "metrics", "risks", "rollout", "questions"]}
LIMIT = {"case-study": 4, "prd": 6}

def inline(html):
    font = base64.b64encode((SKILL / "assets/fonts/PlusJakartaSans-Variable.woff2").read_bytes()).decode()
    css = ('@font-face{font-family:"Plus Jakarta Sans";font-weight:200 800;src:url(data:font/woff2;base64,%s) format("woff2")}\n' % font
           + (SKILL / "assets/saka.css").read_text())
    out, n = re.subn(r'<link[^>]*href="saka\.css"[^>]*>', lambda m: "<style>" + css + "</style>", html)
    if not n: sys.exit('Error: keep <link rel="stylesheet" href="saka.css"> in the document head.')
    return out

def draw_charts(raw):
    """Replace every chart spec with its drawing. Returns the page and any problems."""
    bad = []
    def one(m):
        try: return chart.figure(json.loads(m.group(1)))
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

def to_pdf(html, pdf):
    try:
        from playwright.sync_api import sync_playwright
        with sync_playwright() as p:
            browser = None
            for exe in [None, *sorted(glob.glob("/opt/pw-browsers/chromium-*/chrome-linux*/chrome"))]:
                try: browser = p.chromium.launch(executable_path=exe) if exe else p.chromium.launch(); break
                except Exception: continue
            if browser is None: raise RuntimeError("no Chromium found")
            page = browser.new_page(); page.set_content(html); page.evaluate("document.fonts.ready")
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
        if not re.search(r'class="prio', row): bad.append(f"{rid}: no priority")
        acc = re.search(r'<td class="accept">(.*?)</td>', row, re.S)
        if not acc or len(re.sub(r"<[^>]+>", "", acc.group(1)).split()) < 4: bad.append(f"{rid}: no clear way to test it")
        must += 'prio must' in row
    if not ids: bad.append("no requirements found")
    if len(ids) != len(set(ids)): bad.append("two requirements share an ID")
    if ids and must / len(ids) > 0.6: warn.append(f"{must} of {len(ids)} requirements are Must: is everything really essential?")
    goals = re.search(r'data-section="goals".*?</section>', body, re.S)
    if goals and "data-nongoals" not in goals.group(0): bad.append("goals: say what this version will not do")
    qs = re.search(r'data-section="questions".*?</section>', body, re.S)
    for row in re.findall(r"<tr>(\s*<td.*?)</tr>", qs.group(0) if qs else "", re.S):
        if any(not re.sub(r"<[^>]+>", "", c).strip() for c in re.findall(r"<td.*?</td>", row, re.S)): bad.append("an open question has no owner or deadline")
    for m in re.finditer(r"\b(user-friendly|intuitive|fast|easy to use|simple)\b", unescape(re.sub(r"<[^>]+>", " ", sec.group(0) if sec else "")), re.I):
        warn.append(f'requirement uses a word nobody can test: "{m.group(0)}"')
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
        if nxt < 0 or (stop >= 0 and nxt > stop): bad.append("a chart or figure has no source line")
    for name in ("results", "metrics"):
        res = re.search(r'data-section="%s".*?</section>' % name, body, re.S)
        if not res: continue
        rows = len(re.findall(r"<tr>\s*<td", res.group(0))); st = len(re.findall(r'class="status', res.group(0)))
        if rows != st: bad.append(f"{name}: {rows} row(s) but {st} status label(s)")
    bad += check_prd(body, warn) if kind and kind.group(1) == "prd" else []
    # paragraphs with a money amount or percentage but no link or source line in the same section
    for sec in re.findall(r"<section.*?</section>", body, re.S):
        t = unescape(re.sub(r"<[^>]+>", " ", sec))
        if re.search(r"\d[\d.,]*\s?%|Rp\s?\d|\$\s?\d|\d+\s+(million|juta|billion|miliar)", t) and not re.search(r'class="source"|href=', sec):
            warn.append("numbers without a source in: " + " ".join(t.split())[:70])
    for w in ("leverag", "seamless", "cutting-edge", "game-chang"):
        if w in text.lower(): warn.append(f'plain-language rule: "{w}"')
    if shutil.which("pdfinfo"):
        info = subprocess.run(["pdfinfo", str(pdf)], capture_output=True, text=True).stdout
        n = int(re.search(r"Pages:\s+(\d+)", info).group(1)); print("Pages:", n)
        if n > max_pages: bad.append(f"{n} pages, limit {max_pages}: cut words")
        fonts = subprocess.run(["pdffonts", str(pdf)], capture_output=True, text=True).stdout
        if "Jakarta" not in fonts: bad.append("Plus Jakarta Sans is not in the PDF")
        for i in range(1, n + 1):
            words = len(subprocess.run(["pdftotext", "-f", str(i), "-l", str(i), str(pdf), "-"], capture_output=True, text=True).stdout.split())
            if words < 60: warn.append(f"page {i} is nearly empty ({words} words)")
    else: warn.append("poppler not found: pages and fonts not checked")
    return bad, warn

def main():
    a = argparse.ArgumentParser(); a.add_argument("html"); a.add_argument("--out", required=True); a.add_argument("--max-pages", type=int)
    a = a.parse_args(); raw = Path(a.html).read_text(encoding="utf-8"); pdf = Path(a.out)
    page, chart_bad = draw_charts(raw)
    print("Engine:", to_pdf(inline(page), pdf))
    if shutil.which("pdftoppm"):
        for old in pdf.parent.glob(pdf.stem + "-page-*.png"): old.unlink()
        subprocess.run(["pdftoppm", "-r", "80", "-png", str(pdf), str(pdf.with_suffix("")) + "-page"], check=True)
        print("Look at:", *sorted(str(p) for p in pdf.parent.glob(pdf.stem + "-page-*.png")), sep="\n  ")
    kind = re.search(r'data-type="([^"]+)"', raw)
    bad, warn = check(page, pdf, a.max_pages or LIMIT.get(kind.group(1) if kind else "", 4))
    left = len(re.findall(r"\[\[.*?\]\]", raw))
    if left and not any("placeholder" in b for b in bad): bad.append(f"{left} placeholder(s) not filled")
    bad = chart_bad + bad
    for w in warn: print("Check by eye:", w)
    for b in bad: print("FAILED:", b)
    print("Result:", "FAILED" if bad else "passed"); sys.exit(1 if bad else 0)

if __name__ == "__main__": main()
