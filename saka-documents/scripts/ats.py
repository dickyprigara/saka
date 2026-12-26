"""Resume helpers for hiring software (ATS): what software reads, what it may miss, and a Word copy."""
import re, subprocess, shutil
from html import unescape
from pathlib import Path

HEADINGS = {
    "summary": r"(professional |career )?(summary|profile)|ringkasan( profesional)?|profil",
    "experience": r"(work |professional |relevant )?experience|employment history|pengalaman( kerja| profesional)?",
    "skills": r"(core |key |technical )?skills|keahlian|keterampilan",
    "education": r"education( (&|and) (training|certifications?))?|pendidikan( (&|dan) pelatihan)?",
    "other": r"(personal |selected )?projects|proyek|(licenses (&|and) )?certifications?( (&|and) awards)?|awards|training|languages|activities|leadership( (&|and) activities)?|volunteer( experience| work)?|publications|sertifikasi( (&|dan) penghargaan)?|penghargaan|pelatihan|bahasa|organisasi|kegiatan"}
MON = r"(Jan|Feb|Mar|Apr|May|Mei|Jun|Jul|Aug|Agu|Sep|Oct|Okt|Nov|Dec|Des)[a-z]*\.? (19|20)\d\d"
DATES = re.compile(rf"^({MON}|\d\d/(19|20)\d\d)\s*[–-]\s*({MON}|\d\d/(19|20)\d\d|Present|Now|Sekarang)$")
ODD = re.compile(r"[→←➔➜►▶★☆✓✔✗●■◆❖✉☎\U0001F000-\U0001FAFF]")

def plain(h): return " ".join(unescape(re.sub(r"<[^>]+>", " ", h)).split())
def words(t): return re.findall(r"[^\s•|]+", t)

def readings(pdf):
    """The text as two different programs read it."""
    out = {}
    if shutil.which("pdftotext"): out["reader 1"] = subprocess.run(["pdftotext", str(pdf), "-"], capture_output=True, text=True).stdout
    try:
        import pypdf; out["reader 2"] = "\n".join(p.extract_text() for p in pypdf.PdfReader(str(pdf)).pages)
    except ImportError: pass
    try:
        import pypdfium2; out["reader 3"] = "\n".join(p.get_textpage().get_text_range() for p in pypdfium2.PdfDocument(str(pdf)))  # what Google Drive and Chrome use
    except ImportError: pass
    return out

def lost_words(body, text):
    """Words that software joins, splits or drops."""
    flat = re.sub(r"\s+", " ", text); src = re.sub(r"</(p|li|h1|h2|h3|td|th|div|span|b|a)>", " \\g<0>", re.sub(r"(?s)^.*?<body[^>]*>|<style.*?</style>|<svg.*?</svg>", "", body))
    out = []
    for block in re.findall(r"(?s)<(?:p|li|h1|h2|h3)\b[^>]*>(.*?)</(?:p|li|h1|h2|h3)>", src):
        for w in words(unescape(re.sub(r"<[^>]+>", "", block))):
            w = w.strip("()[],.;:'\"“”")
            if w and w not in flat and w not in out: out.append(w)
    return out

def joined_words(body, text):
    """Neighbouring words that software reads as one, such as "offull" for "of full"."""
    flat = re.sub(r"\s+", " ", text); out = []
    src = re.sub(r"(?s)^.*?<body[^>]*>|<style.*?</style>|<svg.*?</svg>", "", body)
    for block in re.findall(r"(?s)<(?:p|li|h1|h2|h3)\b[^>]*>(.*?)</(?:p|li|h1|h2|h3)>", src):
        w = " ".join(unescape(re.sub(r"<[^>]+>", "", block)).split()).split(" ")
        for a, b in zip(w, w[1:]):
            if a and b and f"{a} {b}" not in flat and a + b in flat and a + b not in out: out.append(a + b)
    return out

def check(body, pdf, warn):
    bad = []
    heads = {m[0]: plain(m[1]) for m in re.findall(r'data-section="([^"]+)"[^>]*>\s*<h2>(.*?)</h2>', body, re.S)}
    for k in ("summary", "experience", "skills", "education"):
        if k in heads and not re.fullmatch(HEADINGS[k], heads[k], re.I): bad.append(f'heading "{heads[k]}": software may not know it. Use a standard one, such as "{k.capitalize()}"')
    anyhead = "|".join(HEADINGS.values())
    for k, h in heads.items():
        if k not in HEADINGS and not re.fullmatch(anyhead, h, re.I): warn.append(f'heading "{h}" is not a standard one')
    contact = plain((re.search(r'data-section="contact".*?</header>', body, re.S) or [""])[0])
    if not re.search(r"\+?\d[\d\s()-]{7,}\d", contact): bad.append("contact: no phone number")
    for d in re.findall(r'class="dates">(.*?)</', body, re.S):
        d = plain(d).strip("| ")
        if re.search(r"\d{4}", d) and not DATES.match(d): bad.append(f'dates "{d}": write them like "Mar 2023 – Present"')
    text = plain(re.sub(r"(?s)^.*?<body[^>]*>", "", body))
    odd = sorted(set(ODD.findall(text)))
    if odd: bad.append(f"symbols software may drop: {' '.join(odd)}. Use words, such as \"from 5 to 15\"")
    if re.search(r"\b(?:\w ){4,}\w\b", text): bad.append("letters with spaces between them: software reads them as separate words")
    if re.search(r'<h3>[^<]*\b(Sr|Jr|Mgr|Eng|Asst|Exec)\b', body): warn.append("write job titles in full: Senior, not Sr")
    if Path(pdf).stat().st_size > 2_400_000: bad.append("the file is over 2.4 MB; some systems stop reading at 2.5 MB")
    if shutil.which("pdffonts") and "Type 3" in subprocess.run(["pdffonts", str(pdf)], capture_output=True, text=True).stdout: bad.append("the font is stored as shapes, which some software can't read")
    for name, t in readings(pdf).items():
        lost = lost_words(body, t)
        if lost: bad.append(f"{name} can't find {len(lost)} word(s): {', '.join(lost[:6])}")
        glued = joined_words(body, t)
        if glued: bad.append(f"{name} joins {len(glued)} pair(s) of words: {', '.join(glued[:6])}")
        at, flat = 0, " ".join(t.split())
        for h in map(plain, re.findall(r"<h[123]>(.*?)</h[123]>", body, re.S)):
            i = flat.find(h, at)
            if i < 0: bad.append(f'{name} finds "{h}" in the wrong place'); break
            at = i + len(h)
    return bad

def short_forms(body):
    text = plain(body); found = sorted(set(re.findall(r"\b[A-Z]{3,5}\b", text)))
    return [a for a in found if f"({a})" not in text]

def match(body, terms):
    text = " ".join(re.sub(r"[^\w+#./ -]", " ", plain(re.sub(r"(?s)^.*?<body[^>]*>", "", body)).lower()).split())
    terms = [t.strip() for t in terms if t.strip() and not t.startswith("#")]
    has = lambda t: re.search(r"(?<!\w)" + re.escape(t.lower()) + r"(?:s|es)?(?!\w)", text)
    return [t for t in terms if has(t)], [t for t in terms if not has(t)]

def docx(body, out, title):
    """The same resume as a plain Word file: real headings, bullets and links, no tables."""
    from html.parser import HTMLParser
    from docx import Document
    from docx.enum.text import WD_TAB_ALIGNMENT
    from docx.opc.constants import RELATIONSHIP_TYPE as RT
    from docx.oxml import OxmlElement
    from docx.oxml.ns import qn
    from docx.shared import Cm, Pt, RGBColor
    doc = Document(); s = doc.sections[0]; s.page_width, s.page_height = Cm(21), Cm(29.7)
    s.left_margin = s.right_margin = Cm(1.7); s.top_margin = s.bottom_margin = Cm(1.4)
    NAVY, INK, GREY = RGBColor(27, 58, 107), RGBColor(20, 32, 46), RGBColor(74, 87, 104)
    def style(name, size, color, bold, before, after):
        st = doc.styles[name]; st.font.name = "Arial"; st.font.size = Pt(size); st.font.color.rgb = color; st.font.bold = bold; st.font.italic = False
        rf = st.element.get_or_add_rPr().get_or_add_rFonts()
        for a in ("w:asciiTheme", "w:hAnsiTheme", "w:eastAsiaTheme", "w:cstheme"): rf.attrib.pop(qn(a), None)
        for a in ("w:ascii", "w:hAnsi", "w:cs", "w:eastAsia"): rf.set(qn(a), "Arial")
        f = st.paragraph_format; f.space_before = Pt(before); f.space_after = Pt(after); f.line_spacing = 1.05
    style("Normal", 9.5, INK, False, 0, 2); style("Title", 20, INK, True, 0, 0); style("Heading 1", 11.5, NAVY, True, 8, 3)
    style("Heading 2", 10, INK, True, 5, 0); style("List Bullet", 9.5, INK, False, 0, 1.5)
    ppr = doc.styles["Title"].element.get_or_add_pPr()
    for b in ppr.findall(qn("w:pBdr")): ppr.remove(b)
    doc.styles["Heading 1"].paragraph_format.keep_with_next = doc.styles["Heading 2"].paragraph_format.keep_with_next = True
    class P(HTMLParser):
        par = None; bold = 0; href = None; skip = 0
        def handle_starttag(self, t, a):
            a = dict(a); c = a.get("class", "")
            if t in ("head", "style", "script"): self.skip += 1
            elif t in ("h1", "h2", "h3", "p", "li"):
                self.par = doc.add_paragraph(style={"h1": "Title", "h2": "Heading 1", "h3": "Heading 2", "li": "List Bullet"}.get(t, "Normal")); self.kind = c
                if c == "org": self.par.paragraph_format.keep_with_next = True
            elif t in ("b", "strong"): self.bold += 1
            elif t == "a": self.href = a.get("href")
        def handle_endtag(self, t):
            if t in ("head", "style", "script"): self.skip -= 1
            elif t in ("h1", "h2", "h3", "p", "li"): self.par = None
            elif t in ("b", "strong"): self.bold -= 1
            elif t == "a": self.href = None
        def handle_data(self, d):
            if self.skip or self.par is None or not d: return
            d = re.sub(r"\s+", " ", d)
            if not self.par.text and not self.par._p.findall(qn("w:hyperlink")): d = d.lstrip()
            if not d: return
            r = self.par.add_run(d); r.bold = True if self.bold or self.kind == "headline" else None
            if self.kind in ("contact", "source"): r.font.color.rgb = GREY
            if self.kind == "org": r.font.color.rgb = NAVY
            if self.href:
                r.font.color.rgb = RGBColor(29, 79, 158); r.font.underline = True
                h = OxmlElement("w:hyperlink"); h.set(qn("r:id"), doc.part.relate_to(self.href, RT.HYPERLINK, is_external=True)); self.par._p.append(h); h.append(r._r)
    P().feed(re.sub(r"(?s)<!--.*?-->", "", body))
    cp = doc.core_properties; cp.title, cp.author, cp.comments = title, plain((re.search(r"<h1>(.*?)</h1>", body, re.S) or ["", ""])[1]), ""
    doc.save(out)
    t = "\n".join("".join(x.text or "" for x in p._p.iter(qn("w:t"))) for p in doc.paragraphs)
    return lost_words(body, t)
