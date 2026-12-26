#!/usr/bin/env python3
"""Turn a Saka slide deck into an editable PowerPoint file.

Called by build.py --pptx. Chromium measures each slide; this file then writes real text boxes,
tables, shapes and charts at the same places, with speaker notes. Charts keep their data, so they
can be edited in PowerPoint. Needs: pip install python-pptx
"""
import json, re

MEASURE = """() => {
  const css = (e) => getComputedStyle(e);
  const box = (e, s) => { const r = e.getBoundingClientRect(), b = s.getBoundingClientRect(); return [r.left - b.left, r.top - b.top, r.width, r.height]; };
  // keep the browser's line breaks in short balanced text, so a title never leaves one word alone
  const breaks = (e, node, s) => { if (!e.matches('h1,h2,.numbers p')) return s.replace(/\\s+/g, ' '); let out = '', last = breaks.top;
    for (const m of node.data.matchAll(/\\S+/g)) { const g = document.createRange(); g.setStart(node, m.index); g.setEnd(node, m.index + m[0].length); const y = Math.round(g.getBoundingClientRect().top);
      out += (out || last !== null ? (last !== null && Math.abs(y - last) > 12 ? '\\v' : ' ') : '') + m[0]; last = y; } breaks.top = last; return out; };
  const runs = (e) => { const out = []; breaks.top = null; const w = document.createTreeWalker(e, NodeFilter.SHOW_TEXT); let t;
    while ((t = w.nextNode())) { const p = t.parentElement, c = css(p), a = p.closest('a'); const s = breaks(e, t, t.data);
      if (s) out.push({t: s, color: c.color, bold: +c.fontWeight >= 600, size: parseFloat(c.fontSize), href: a ? a.href : ''}); }
    if (out.length) { out[0].t = out[0].t.trimStart(); out[out.length - 1].t = out[out.length - 1].t.trimEnd(); } return out.filter(r => r.t); };
  const text = (e, s) => { const c = css(e); return {box: box(e, s), runs: runs(e), align: c.textAlign, line: parseFloat(c.lineHeight), bullet: e.tagName === 'LI'}; };
  return [...document.querySelectorAll('.slide')].map((s) => {
    const o = {bg: css(s).backgroundColor, cards: [], texts: [], tables: [], charts: [], notes: ''};
    const n = s.querySelector('.notes'); if (n) o.notes = n.textContent.trim();
    for (const e of s.querySelectorAll('.numbers>div,.steps>div,.notice')) { const c = css(e); o.cards.push({box: box(e, s), fill: c.backgroundColor, line: c.borderTopColor, w: parseFloat(c.borderTopWidth), r: parseFloat(c.borderTopLeftRadius)}); }
    for (const e of s.querySelectorAll('svg[data-saka-spec]')) o.charts.push({box: box(e, s), spec: e.getAttribute('data-saka-spec')});
    for (const t of s.querySelectorAll('table')) o.tables.push({box: box(t, s), rows: [...t.rows].map(r => ({h: r.getBoundingClientRect().height, head: !!r.querySelector('th'),
      cells: [...r.cells].map(c => ({w: c.getBoundingClientRect().width, align: css(c).textAlign, runs: runs(c)}))}))});
    for (const e of s.querySelectorAll('h1,h2,h3,p,li,.numbers b')) { if (e.closest('table,.notes,svg')) continue; const x = text(e, s); if (x.runs.length) o.texts.push(x); }
    return o; });
}"""

def write(slides, path, title):
    from pptx import Presentation
    from pptx.chart.data import CategoryChartData
    from pptx.dml.color import RGBColor
    from pptx.enum.chart import XL_CHART_TYPE, XL_LABEL_POSITION, XL_LEGEND_POSITION, XL_TICK_LABEL_POSITION, XL_TICK_MARK
    from pptx.enum.dml import MSO_LINE
    from pptx.enum.shapes import MSO_SHAPE
    from pptx.enum.text import MSO_ANCHOR, PP_ALIGN
    from pptx.oxml.ns import qn
    from pptx.util import Emu, Pt
    from lxml import etree
    import chart as saka

    FONT, PX = "Plus Jakarta Sans", 6350                       # 1920 px wide = 13.333 in
    emu = lambda v: Emu(int(round(v * PX)))
    pt = lambda px: Pt(round(px / 2 * 2) / 2)                  # 1 px = 0.5 pt
    def rgb(c):
        if c.startswith("#"): return RGBColor.from_string(c[1:].upper())
        n = [float(x) for x in re.findall(r"[\d.]+", c)]; return RGBColor(*(int(x) for x in n[:3]))
    clear = lambda c: c.startswith("rgba") and c.rstrip(") ").endswith(" 0")
    ALIGN = {"right": PP_ALIGN.RIGHT, "end": PP_ALIGN.RIGHT, "center": PP_ALIGN.CENTER}

    def fill_text(tf, runs, align, line=None):
        p = tf.paragraphs[0]; p.alignment = ALIGN.get(align, PP_ALIGN.LEFT)
        if line: p.line_spacing = Pt(line / 2)
        for r in runs:
          for k, part in enumerate(r["t"].split("\v")):
            if k: p.add_line_break()
            if not part: continue
            x = p.add_run(); x.text = part; f = x.font; f.name = FONT; f.size = pt(r["size"]); f.bold = r["bold"]; f.color.rgb = rgb(r["color"])
            if r["href"].startswith(("http", "mailto")): x.hyperlink.address = r["href"]
        return p

    def add_text(sl, t):
        x, y, w, h = t["box"]; pad = 28 if t["bullet"] else 0
        b = sl.shapes.add_textbox(emu(x - pad), emu(y), emu(w + pad + 6), emu(h)); tf = b.text_frame; tf.word_wrap = True
        tf.margin_left = tf.margin_right = tf.margin_top = tf.margin_bottom = 0
        p = fill_text(tf, t["runs"], t["align"], t["line"])
        if t["bullet"]:
            pr = p._p.get_or_add_pPr(); pr.set("marL", str(pad * PX)); pr.set("indent", str(-pad * PX))
            bu = etree.SubElement(pr, qn("a:buChar")); bu.set("char", "•")
        return b

    def add_card(sl, c):
        x, y, w, h = c["box"]; s = sl.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, emu(x), emu(y), emu(w), emu(h))
        s.adjustments[0] = min(.5, c["r"] / min(w, h)); s._element.remove(s._element.find(qn("p:style")))  # no theme shadow
        if clear(c["fill"]): s.fill.background()
        else: s.fill.solid(); s.fill.fore_color.rgb = rgb(c["fill"])
        s.line.color.rgb = rgb(c["line"]); s.line.width = Pt(max(.75, c["w"] / 2))

    def border(cell, side, color, w):
        pr = cell._tc.get_or_add_tcPr(); ln = etree.SubElement(pr, qn(f"a:{side}")); ln.set("w", str(int(w * 12700)))
        if color is None: etree.SubElement(ln, qn("a:noFill"))
        else: etree.SubElement(etree.SubElement(ln, qn("a:solidFill")), qn("a:srgbClr")).set("val", color)

    def add_table(sl, t):
        x, y, w, h = t["box"]; rows = t["rows"]; gf = sl.shapes.add_table(len(rows), len(rows[0]["cells"]), emu(x), emu(y), emu(w), emu(h)); tb = gf.table
        gf._element.graphic.graphicData.tbl.tblPr.find(qn("a:tableStyleId")).text = "{2D5ABB26-0587-4C30-8999-92F81FD0307C}"  # no style, no grid
        tb.first_row = True; tb.horz_banding = False
        for j, c in enumerate(rows[0]["cells"]): tb.columns[j].width = emu(c["w"])
        for i, r in enumerate(rows):
            tb.rows[i].height = emu(r["h"])
            for j, c in enumerate(r["cells"]):
                cell = tb.cell(i, j); cell.margin_left = cell.margin_right = emu(24); cell.margin_top = cell.margin_bottom = emu(8); cell.vertical_anchor = MSO_ANCHOR.MIDDLE
                fill_text(cell.text_frame, c["runs"], c["align"]); cell.text_frame.word_wrap = True
                for side in ("lnL", "lnR", "lnT"): border(cell, side, None, 0)
                border(cell, "lnB", None if r["head"] else "C9D1DB", 1)
                if r["head"]: cell.fill.solid(); cell.fill.fore_color.rgb = RGBColor.from_string("E6EAF0")
                else: cell.fill.background()

    def number_format(c):
        q = lambda s: '"' + s.replace('"', "") + '"' if s else ""
        d = c.get("decimals", 0); return q(c.get("prefix", "")) + "#,##0" + ("." + "0" * d if d else "") + q(c.get("suffix", ""))

    def add_chart(sl, item):
        c = json.loads(item["spec"]); x, y, w, h = item["box"]; kind, f = c["type"], c.get("focus"); d = CategoryChartData(); fmt = number_format(c)
        if kind == "hbar": names, series = [i["label"] for i in c["items"]], [("Value", [i["value"] for i in c["items"]])]
        else: names, series = c["categories"], [(s["name"], s["values"]) for s in c["series"]]
        d.categories = names
        for n, v in series: d.add_series(n, v)
        xl = {"hbar": XL_CHART_TYPE.BAR_CLUSTERED, "bar": XL_CHART_TYPE.COLUMN_CLUSTERED, "line": XL_CHART_TYPE.LINE_MARKERS}[kind]
        ch = sl.shapes.add_chart(xl, emu(x), emu(y - 10), emu(w), emu(h + 20), d).chart
        ch.has_title = False; ch.has_legend = kind == "bar" and len(series) > 1; ch.font.name = FONT; ch.font.size = Pt(13); ch.font.color.rgb = rgb(saka.INK)
        if ch.has_legend: ch.legend.position = XL_LEGEND_POSITION.TOP; ch.legend.include_in_layout = False
        ca, va, plot = ch.category_axis, ch.value_axis, ch.plots[0]
        ca.has_major_gridlines = False; ca.major_tick_mark = XL_TICK_MARK.NONE; ca.format.line.color.rgb = rgb(saka.AXIS)
        va.major_tick_mark = XL_TICK_MARK.NONE; va.format.line.fill.background()
        top = max(v for _, vs in series for v in vs)
        if kind == "line":
            ticks = saka.scale(0 if c.get("zero", True) else min(v for _, vs in series for v in vs), top)
            va.minimum_scale, va.maximum_scale, va.major_unit = ticks[0], ticks[-1], ticks[1] - ticks[0]
            va.has_major_gridlines = True; va.major_gridlines.format.line.color.rgb = rgb(saka.GRID); va.tick_labels.number_format = fmt; va.tick_labels.number_format_is_linked = False
            for s, (col, wd, dash) in zip(plot.series, saka.styles([n for n, _ in series], f)):
                s.smooth = False; s.format.line.color.rgb = rgb(col); s.format.line.width = Pt(wd * 1.4); s.marker.style = None
                if dash: s.format.line.dash_style = MSO_LINE.DASH
                from pptx.enum.chart import XL_MARKER_STYLE
                s.marker.style = XL_MARKER_STYLE.NONE; last = s.points[len(names) - 1]; last.marker.style = XL_MARKER_STYLE.CIRCLE; last.marker.size = 8
                last.marker.format.fill.solid(); last.marker.format.fill.fore_color.rgb = rgb(col); last.marker.format.line.color.rgb = rgb(col)
                tf = last.data_label.text_frame; tf.text = f"{s.name} {saka.fmt(c, s.values[-1])}"; r = tf.paragraphs[0].runs[0].font
                r.size = Pt(13); r.bold = True; r.name = FONT; r.color.rgb = rgb(col); last.data_label.position = XL_LABEL_POSITION.ABOVE
        else:
            va.minimum_scale = 0; va.maximum_scale = top * 1.12; va.has_major_gridlines = False; va.visible = False; plot.gap_width = 55 if kind == "hbar" else 45
            if kind == "hbar": ca.reverse_order = True
            plot.has_data_labels = True; dl = plot.data_labels; dl.number_format = fmt; dl.number_format_is_linked = False; dl.position = XL_LABEL_POSITION.OUTSIDE_END; dl.font.size = Pt(13); dl.font.name = FONT
            multi = len(series) > 1; cols = saka.styles([n for n, _ in series], f) if multi else None
            for k, s in enumerate(plot.series):
                s.invert_if_negative = False; s.format.fill.solid(); s.format.fill.fore_color.rgb = rgb(cols[k][0] if multi else saka.NAVY)
                if not multi and f in names:
                    p = s.points[names.index(f)]; p.format.fill.solid(); p.format.fill.fore_color.rgb = rgb(saka.ORANGE)

    prs = Presentation(); prs.slide_width, prs.slide_height = emu(1920), emu(1080); prs.core_properties.title = title; prs.core_properties.author = ""
    from datetime import datetime, timezone
    prs.core_properties.last_modified_by = prs.core_properties.comments = ""; prs.core_properties.created = prs.core_properties.modified = datetime.now(timezone.utc).replace(tzinfo=None)
    for n, o in enumerate(slides, 1):
        sl = prs.slides.add_slide(prs.slide_layouts[5]); bg = sl.background.fill; bg.solid(); bg.fore_color.rgb = rgb(o["bg"]) if not clear(o["bg"]) else RGBColor(255, 255, 255)
        for c in o["cards"]: add_card(sl, c)
        for t in o["tables"]: add_table(sl, t)
        for c in o["charts"]: add_chart(sl, c)
        biggest = max(o["texts"], key=lambda t: max(r["size"] for r in t["runs"]) if t["box"][1] < 700 and t["box"][2] > 900 else 0)
        for t in o["texts"]:
            if t is biggest:  # the real title placeholder, so outline view and screen readers work
                b = sl.shapes.title; x, y, w, h = t["box"]; b.left, b.top, b.width, b.height = emu(x), emu(y), emu(1680), emu(h); tf = b.text_frame; tf.word_wrap = True; tf.vertical_anchor = MSO_ANCHOR.TOP
                tf.margin_left = tf.margin_right = tf.margin_top = tf.margin_bottom = 0; fill_text(tf, t["runs"], "left", t["line"])
            else: add_text(sl, t)
        dark = sum(rgb(o["bg"])) < 380 if not clear(o["bg"]) else False
        add_text(sl, {"box": [1680, 1004, 120, 32], "runs": [{"t": str(n), "color": "#ffffff" if dark else saka.MUTED, "bold": False, "size": 24, "href": ""}], "align": "right", "line": 32, "bullet": False})
        if o["notes"]: sl.notes_slide.notes_text_frame.text = o["notes"]
    prs.save(path)
