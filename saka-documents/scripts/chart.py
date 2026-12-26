#!/usr/bin/env python3
"""Draw a Saka chart from numbers. Positions always come from the data, never by hand.

In a document (build.py draws it):
  <script type="application/json" data-chart>{ ...spec... }</script>
Alone:  python3 chart.py spec.json -o chart.svg

Spec
  type      "hbar" | "bar" | "line"
  title     the insight as a sentence (required)
  source    "text" or [{"text": "...", "url": "..."}] (if it is missing, the chart says "No source given")
  items     hbar: [{"label": "A", "value": 3}, ...]
  categories, series   bar and line: ["Jul", ...], [{"name": "Price", "values": [...]}]
  focus     label, category or series name to show in orange (optional, one only)
Optional: prefix, suffix ("%"), unit (word added to the focus value), decimals (0-3), note,
  lang ("en" | "id"), size ("full" | "half" | "slide"), show_title (false if the heading above already says it),
  zero (line only; false lets the axis start above zero, and the note then says so)
"""
import argparse, json, math, re, sys
from html import escape

INK, MUTED, GRID, AXIS = "#14202e", "#4a5768", "#e6eaf0", "#667386"
NAVY, ORANGE, GREY, TEAL = "#1b3a6b", "#c2600a", "#667386", "#2a8c82"
FONT = "'Plus Jakarta Sans',Arial,sans-serif"
S = 9.5  # type size in points
WIDTHS = {"full": 493, "half": 236, "slide": 340}  # slide: scaled up to about 1000px, so type stays above 24px
WORDS = {"en": {"source": "Source", "zero": "The axis doesn’t start at zero.", "none": "No source given"}, "id": {"source": "Sumber", "zero": "Sumbu tidak dimulai dari nol.", "none": "Sumber belum ada"}}

class ChartError(ValueError): pass

def need(ok, msg):
    if not ok: raise ChartError(msg)

def is_num(v): return isinstance(v, (int, float)) and not isinstance(v, bool) and math.isfinite(v)
def width(s, size=S, bold=False): return sum(.3 if c in "iljtfrI.,:' " else .86 if c in "mwMW%" else .6 for c in str(s)) * size * (1.06 if bold else 1)

def check(c):
    need(isinstance(c, dict), "the chart must be a JSON object")
    kind = c.get("type")
    need(kind in ("hbar", "bar", "line"), f"unknown type {kind!r}: use hbar, bar or line")
    need(str(c.get("title", "")).strip(), "no title: say what the chart shows as a sentence")
    src = c.get("source")
    need(not src or isinstance(src, str) or all(isinstance(s, dict) and s.get("text") for s in src), 'the source must be text, or a list with "text" and "url"')
    need(c.get("lang", "en") in WORDS, "lang must be en or id")
    need(c.get("size", "full") in WIDTHS, f"size must be one of: {', '.join(WIDTHS)}")
    need(c.get("decimals", 0) in (0, 1, 2, 3), "decimals must be 0 to 3")
    if kind == "hbar":
        items = c.get("items") or []
        need(2 <= len(items) <= 12, f"hbar takes 2 to 12 items, this has {len(items)}: group the small ones as Other")
        names, rows = [i.get("label") for i in items], [[i.get("value") for i in items]]
        need(all(isinstance(n, str) and n.strip() for n in names), "every item needs a label")
    else:
        names, series = c.get("categories") or [], c.get("series") or []
        low, top = (2, 8) if kind == "bar" else (3, 12)
        need(low <= len(names) <= top, f"{kind} takes {low} to {top} categories, this has {len(names)}" + (": use bar for two points" if kind == "line" and len(names) == 2 else ""))
        need(1 <= len(series) <= 3, f"{kind} takes 1 to 3 series, this has {len(series)}: split the chart")
        need(all(str(s.get("name", "")).strip() for s in series), "every series needs a name")
        need(len({s["name"] for s in series}) == len(series), "two series share a name")
        for s in series: need(len(s.get("values") or []) == len(names), f"{s['name']}: {len(s.get('values') or [])} values for {len(names)} categories")
        rows = [s["values"] for s in series]
    need(len(set(names)) == len(names), "two labels are the same")
    need(all(len(str(n)) <= 34 for n in names), "a label is longer than 34 characters: shorten it")
    for r in rows:
        for v in r: need(is_num(v), f"{v!r} is not a number: a missing value can't be drawn"); need(v >= 0, f"{v} is negative: this script only draws zero or more")
    need(any(v > 0 for r in rows for v in r), "every value is zero: there is nothing to show")
    need(kind == "line" or c.get("zero", True) is not False, "bars must start at zero")
    f = c.get("focus")
    if f is not None:
        multi = kind == "line" or (kind == "bar" and len(c["series"]) > 1)
        allowed = [s["name"] for s in c["series"]] if multi else names
        need(f in allowed, f"focus {f!r} is not one of: {', '.join(map(str, allowed))}")

def fmt(c, v, unit=False):
    s = f"{v:,.{c.get('decimals', 0)}f}"
    if c.get("lang") == "id": s = s.translate(str.maketrans(",.", ".,"))
    return f"{c.get('prefix', '')}{s}{c.get('suffix', '')}" + (f" {c['unit']}" if unit and c.get("unit") else "")

def txt(x, y, s, fill=INK, anchor="start", weight=400, size=S):
    return f'<text x="{x:.1f}" y="{y:.1f}" font-family="{FONT}" font-size="{size}" fill="{fill}" text-anchor="{anchor}" font-weight="{weight}" word-spacing=".5">{escape(str(s))}</text>'
def rect(x, y, w, h, fill): return f'<rect x="{x:.1f}" y="{y:.1f}" width="{w:.1f}" height="{h:.1f}" fill="{fill}"/>'
def rule(x1, y1, x2, y2, color, w=.75): return f'<line x1="{x1:.1f}" y1="{y1:.1f}" x2="{x2:.1f}" y2="{y2:.1f}" stroke="{color}" stroke-width="{w}"/>'

def scale(lo, hi, want=4):
    raw = (hi - lo) / want or 1; mag = 10 ** math.floor(math.log10(raw))
    step = next(m * mag for m in (1, 2, 2.5, 5, 10) if m * mag >= raw - 1e-9)
    a, b = math.floor(lo / step + 1e-9), math.ceil(hi / step - 1e-9)
    return [round(i * step, 10) for i in range(a, b + 1)]

def styles(names, focus):
    """Colour, width and dash per series. Never colour alone: the last one is dashed."""
    rest = [(NAVY, 1.75, ""), (GREY, 1.75, "5 3")] if focus is not None else [(NAVY, 2.25, ""), (TEAL, 1.75, ""), (GREY, 1.75, "5 3")]
    out, k = [], 0
    for n in names:
        if n == focus: out.append((ORANGE, 2.75, ""))
        else: out.append(rest[k]); k += 1
    return out

def hbar(c, W):
    items, f = c["items"], c.get("focus"); top = max(i["value"] for i in items)
    left = min(max(width(i["label"], bold=i["label"] == f) for i in items) + 13, W * .42)
    right = max(width(fmt(c, i["value"], i["label"] == f), bold=i["label"] == f) for i in items) + 10
    room, row, out = W - left - right, 22, []
    for n, i in enumerate(items):
        y, w, hot = n * row + 2, i["value"] / top * room, i["label"] == f
        out += [txt(left - 8, y + 10.5, i["label"], anchor="end", weight=600 if hot else 400), rect(left, y, w, 14, ORANGE if hot else NAVY),
                txt(left + w + 6, y + 10.5, fmt(c, i["value"], hot), weight=700 if hot else 400)]
    H = len(items) * row
    return H, out + [rule(left, 0, left, H - 3, AXIS)]

def bar(c, W):
    names, ser, f = c["categories"], c["series"], c.get("focus"); multi = len(ser) > 1
    top = max(v for s in ser for v in s["values"]); head = 22 if multi else 6; base = head + 122; out = []
    st = styles([s["name"] for s in ser], f) if multi else None
    slot = W / len(names); bw = min(slot * .72 / len(ser), 46)
    for n in names: need(width(n) <= slot + 2, f"label {n!r} is too wide for a bar chart: use hbar")
    for s in ser:
        for v in s["values"]: need(width(fmt(c, v)) <= max(bw + 4, slot / len(ser)), "the value labels don't fit: use fewer bars or decimals")
    if multi:
        x = 0
        for s, (col, _, _) in zip(ser, st): out += [rect(x, 2, 9, 9, col), txt(x + 14, 10.5, s["name"], weight=600)]; x += width(s["name"], bold=True) + 32
    for i, n in enumerate(names):
        x0 = slot * (i + .5) - bw * len(ser) / 2
        for k, s in enumerate(ser):
            v = s["values"][i]; h = v / top * 106; hot = (s["name"] if multi else n) == f
            col = st[k][0] if multi else (ORANGE if hot else NAVY)
            out += [rect(x0 + k * bw + (1 if multi else 0), base - h, bw - (2 if multi else 0), h, col), txt(x0 + (k + .5) * bw, base - h - 4, fmt(c, v), anchor="middle", weight=700 if hot else 400)]
        out.append(txt(slot * (i + .5), base + 14, n, anchor="middle", weight=600 if n == f and not multi else 400))
    return base + 19, out + [rule(0, base, W, base, AXIS)]

def line(c, W):
    names, ser, f = c["categories"], c["series"], c.get("focus"); vals = [v for s in ser for v in s["values"]]
    ticks = scale(0 if c.get("zero", True) else min(vals), max(vals)); lo, hi = ticks[0], ticks[-1]
    places = next(d for d in range(0, 8) if all(abs(round(t, d) - t) < 1e-9 for t in ticks))  # never round a tick
    tick = lambda v: fmt({**c, "decimals": places}, v)
    left = max(width(tick(t)) for t in ticks) + 10; first = width(names[0]) / 2; left = max(left, first)
    right = max(max(width(s["name"], bold=True), width(fmt(c, s["values"][-1]), bold=True)) for s in ser) + 14
    base, topy = 138, 8; X = lambda i: left + (W - left - right) * i / (len(names) - 1); Y = lambda v: base - (v - lo) / ((hi - lo) or 1) * (base - topy)
    need(max(map(width, names)) <= X(1) - X(0) + 2, "the labels under the line overlap: shorten them")
    out = []
    for t in ticks: out += [rule(left, Y(t), X(len(names) - 1), Y(t), AXIS if t == lo else GRID), txt(left - 7, Y(t) + 3.3, tick(t), MUTED, "end", size=9)]
    out += [txt(X(i), base + 17, n, anchor="middle") for i, n in enumerate(names)]
    st = styles([s["name"] for s in ser], f)
    for k in sorted(range(len(ser)), key=lambda k: ser[k]["name"] == f):  # focus on top
        col, w, dash = st[k]; pts = " ".join(f"{X(i):.1f},{Y(v):.1f}" for i, v in enumerate(ser[k]["values"]))
        out += [f'<polyline points="{pts}" fill="none" stroke="{col}" stroke-width="{w}" stroke-linejoin="round" stroke-dasharray="{dash or "none"}"/>',
                f'<circle cx="{X(len(names) - 1):.1f}" cy="{Y(ser[k]["values"][-1]):.1f}" r="3" fill="{col}"/>']
    # end labels: keep order, push apart so they never overlap
    order = sorted(range(len(ser)), key=lambda k: Y(ser[k]["values"][-1])); ys = [Y(ser[k]["values"][-1]) for k in order]; gap = 26
    for i in range(1, len(ys)): ys[i] = max(ys[i], ys[i - 1] + gap)
    if ys[-1] > base - 6:
        ys[-1] = base - 6
        for i in range(len(ys) - 2, -1, -1): ys[i] = min(ys[i], ys[i + 1] - gap)
    for k, y in zip(order, ys):
        col, w = st[k][0], 700 if ser[k]["name"] == f else 600; x = X(len(names) - 1) + 8
        out += [txt(x, y - 1, ser[k]["name"], col, weight=w), txt(x, y + 11, fmt(c, ser[k]["values"][-1]), col, weight=w)]
    return base + 22, out

def svg(c):
    check(c); W = WIDTHS[c.get("size", "full")]
    H, parts = {"hbar": hbar, "bar": bar, "line": line}[c["type"]](c, W)
    spec = escape(json.dumps(c, ensure_ascii=False, sort_keys=True), quote=True)
    return f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H:.0f}" role="img" aria-label="{escape(c["title"], quote=True)}" data-saka-spec="{spec}">' + "".join(parts) + "</svg>"

def figure(c):
    """Title, drawing and source line, ready for a document."""
    drawing = svg(c); w = WORDS[c.get("lang", "en")]; src = c.get("source") or w["none"]
    link = lambda s: f'<a href="{escape(s["url"], quote=True)}">{escape(s["text"])}</a>' if s.get("url") else escape(s["text"])
    text = escape(src) if isinstance(src, str) else ", ".join(map(link, src))
    if not re.match(r"(example data|data contoh|no source given|sumber belum ada)", re.sub(r"<[^>]+>", "", text), re.I): text = f'{w["source"]}: {text}'
    note = " ".join(x for x in (escape(c.get("note", "")), w["zero"] if c.get("zero") is False else "") if x)
    title = f'<p class="chart-title">{escape(c["title"])}</p>' if c.get("show_title", True) else ""
    return f'<div class="chart" data-figure>{title}{drawing}</div><p class="source">{note + " " if note else ""}{text.rstrip(".")}.</p>'

if __name__ == "__main__":
    a = argparse.ArgumentParser(); a.add_argument("spec"); a.add_argument("-o", required=True); a = a.parse_args()
    try: out = svg(json.load(open(a.spec, encoding="utf-8")))
    except (ChartError, json.JSONDecodeError) as e: sys.exit(f"FAILED: chart: {e}")
    open(a.o, "w", encoding="utf-8").write(out); print("Wrote", a.o)
