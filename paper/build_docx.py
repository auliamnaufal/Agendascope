#!/usr/bin/env python3
"""Assemble Final_Paper.docx from sections/*.md on top of the lecturer template (see PLAN.md for the markup)."""
import copy
import glob
import json
import os
import re
import sys

from docx import Document
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH, WD_BREAK
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Inches, Pt, RGBColor

ROOT = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(ROOT, "Final_Paper.docx")
SECTIONS = [  # (heading kept from the template, files)
    ("Introduction", ["intro.md"]),
    ("Related Works", ["related_a.md", "related_b.md"]),
    ("Methods", ["methods.md"]),
    ("Result", ["results.md"]),
    ("Discussion", ["discussion.md"]),
    ("Conclusion", ["conclusion.md"]),
]
FIG_LABEL, TAB_LABEL = "Gambar", "Tabel"
MAX_W_IN = 6.5

errors, warnings = [], []


# ---------------------------------------------------------------- data
def load_refs():
    refs = {}
    for f in sorted(glob.glob(os.path.join(ROOT, "refs", "refs_*.json"))):
        for r in json.load(open(f, encoding="utf-8")):
            if r["key"] in refs:
                warnings.append(f"duplicate ref key {r['key']}")
            refs[r["key"]] = r
    return refs


def load_figs():
    p = os.path.join(ROOT, "fig", "figures.json")
    return {f["id"]: f for f in json.load(open(p, encoding="utf-8"))}


REFS = load_refs()
FIGS = load_figs()
META = json.load(open(os.path.join(ROOT, "meta.json"), encoding="utf-8"))
cited = {}  # key -> first order


# ---------------------------------------------------------------- numbering pre-pass
def read_section(name):
    p = os.path.join(ROOT, "sections", name)
    if not os.path.exists(p):
        errors.append(f"missing section file {name}")
        return ""
    return open(p, encoding="utf-8").read().strip() + "\n"


def number_pass(texts):
    nums = {}
    fig_n = tab_n = 0
    for t in texts:
        for m in re.finditer(r"^\{\{(FIG|TABLE)\s+(\w+)\s*\|", t, re.M):
            if m.group(1) == "FIG":
                fig_n += 1
                nums[m.group(2)] = fig_n
            else:
                tab_n += 1
                nums[m.group(2)] = tab_n
    return nums


# ---------------------------------------------------------------- inline formatting
def cite_text(keys):
    items = []
    for k in keys:
        r = REFS.get(k)
        if not r:
            errors.append(f"unknown citation key: {k}")
            items.append(f"{k}?")
            continue
        cited.setdefault(k, len(cited))
        items.append((r["cite_author"], r["year"]))
    items = [i if isinstance(i, tuple) else (i, "") for i in items]
    items.sort(key=lambda x: (x[0].lower(), str(x[1])))
    return "; ".join(f"{a}, {y}" if y != "" else a for a, y in items)


def resolve(text, nums):
    def paren(m):
        keys = [k.strip().lstrip("@") for k in m.group(1).split(";")]
        return "(" + cite_text(keys) + ")"

    def narr(m):
        k = m.group(1)
        r = REFS.get(k)
        if not r:
            errors.append(f"unknown citation key: {k}")
            return f"{k}?"
        cited.setdefault(k, len(cited))
        return f"{r['cite_author']} ({r['year']})"

    def ref(m):
        i = m.group(1)
        if i not in nums:
            errors.append(f"unresolved reference @{i}")
            return "??"
        return str(nums[i])

    text = re.sub(r"\[(@[A-Za-z0-9_]+(?:\s*;\s*@[A-Za-z0-9_]+)*)\]", paren, text)
    text = re.sub(r"@@([A-Za-z0-9_]+)", narr, text)
    text = re.sub(r"@((?:fig|tab)_[A-Za-z0-9_]+)", ref, text)
    return text


TOKEN = re.compile(r"(\*\*.+?\*\*|\*[^*\s][^*]*?\*|`[^`]+`)")


def add_inline(par, text, size=None, bold=None, italic=None, font=None):
    for part in TOKEN.split(text):
        if not part:
            continue
        b, i, mono = bold, italic, False
        if part.startswith("**") and part.endswith("**") and len(part) > 4:
            add_inline(par, part[2:-2], size=size, bold=True, italic=italic, font=font)
            continue
        elif part.startswith("`") and part.endswith("`"):
            part, mono = part[1:-1], True
        elif part.startswith("*") and part.endswith("*") and len(part) > 2:
            part, i = part[1:-1], True
        run = par.add_run(part)
        if b:
            run.bold = True
        if i:
            run.italic = True
        if size:
            run.font.size = Pt(size)
        if mono:
            run.font.name = "Courier New"
            run._r.get_or_add_rPr().rFonts.set(qn("w:hAnsi"), "Courier New")
        elif font:
            run.font.name = font
    return par


# ---------------------------------------------------------------- docx primitives
def set_spacing(par, before=0, after=6, line=1.05, keep_next=False):
    pf = par.paragraph_format
    pf.space_before, pf.space_after, pf.line_spacing = Pt(before), Pt(after), line
    pf.keep_with_next = keep_next


def shade(par_or_cell, fill):
    el = par_or_cell._p.get_or_add_pPr() if hasattr(par_or_cell, "_p") else par_or_cell._tc.get_or_add_tcPr()
    shd = OxmlElement("w:shd")
    shd.set(qn("w:val"), "clear")
    shd.set(qn("w:color"), "auto")
    shd.set(qn("w:fill"), fill)
    el.append(shd)


def bottom_border(par):
    pPr = par._p.get_or_add_pPr()
    b = OxmlElement("w:pBdr")
    bt = OxmlElement("w:bottom")
    for k, v in (("val", "single"), ("sz", "4"), ("space", "1"), ("color", "auto")):
        bt.set(qn("w:" + k), v)
    b.append(bt)
    pPr.append(b)


class Builder:
    def __init__(self, doc, nums):
        self.doc, self.nums = doc, nums
        self.fig_i = self.tab_i = 0

    def p(self, text="", style=None, align=None, size=None, bold=None, italic=None, **sp):
        par = self.doc.add_paragraph(style=style)
        if align is not None:
            par.alignment = align
        if text:
            add_inline(par, text, size=size, bold=bold, italic=italic)
        set_spacing(par, **sp) if sp else None
        return par

    def h1(self, text):
        par = self.p(text, size=14, bold=True, before=14, after=6, keep_next=True)
        return par

    def h2(self, text):
        return self.p(text, size=12, bold=True, before=8, after=4, keep_next=True)

    def h3(self, text):
        return self.p(text, size=12, bold=True, italic=True, before=6, after=3, keep_next=True)

    def body(self, text):
        return self.p(resolve(text, self.nums), align=WD_ALIGN_PARAGRAPH.JUSTIFY, after=6)

    def bullet(self, text):
        par = self.p(resolve("•\t" + text, self.nums), align=WD_ALIGN_PARAGRAPH.JUSTIFY, after=3)
        par.paragraph_format.left_indent = Inches(0.3)
        par.paragraph_format.first_line_indent = Inches(-0.2)
        par.paragraph_format.tab_stops.add_tab_stop(Inches(0.3))
        return par

    def pseudo(self, lines):
        par = self.doc.add_paragraph()
        par.paragraph_format.left_indent = Inches(0.15)
        set_spacing(par, before=4, after=8, line=1.0)
        shade(par, "F2F2F2")
        for n, line in enumerate(lines):
            run = par.add_run(line)
            run.font.name = "Courier New"
            run._r.get_or_add_rPr().rFonts.set(qn("w:hAnsi"), "Courier New")
            run.font.size = Pt(8.5)
            if n < len(lines) - 1:
                run.add_break(WD_BREAK.LINE)

    def figure(self, fid, caption):
        meta = FIGS.get(fid)
        if not meta:
            errors.append(f"figure {fid} not in figures.json")
            return
        path = os.path.join(ROOT, "fig", meta["file"])
        if not os.path.exists(path):
            errors.append(f"missing figure file {path}")
            return
        self.fig_i += 1
        par = self.doc.add_paragraph()
        par.alignment = WD_ALIGN_PARAGRAPH.CENTER
        set_spacing(par, before=6, after=2, line=1.0, keep_next=True)
        par.add_run().add_picture(path, width=Inches(min(float(meta.get("width_in", MAX_W_IN)), MAX_W_IN)))
        cap = self.doc.add_paragraph()
        cap.alignment = WD_ALIGN_PARAGRAPH.CENTER
        set_spacing(cap, after=10, line=1.0)
        add_inline(cap, f"{FIG_LABEL} {self.fig_i}.", size=10, bold=True)
        add_inline(cap, " " + resolve(caption, self.nums), size=10)

    def table(self, tid, caption, rows):
        self.tab_i += 1
        cap = self.doc.add_paragraph()
        cap.alignment = WD_ALIGN_PARAGRAPH.CENTER
        set_spacing(cap, before=8, after=3, line=1.0, keep_next=True)
        add_inline(cap, f"{TAB_LABEL} {self.tab_i}.", size=10, bold=True)
        add_inline(cap, " " + resolve(caption, self.nums), size=10)
        ncol = max(len(r) for r in rows)
        rows = [r + [""] * (ncol - len(r)) for r in rows]
        t = self.doc.add_table(rows=len(rows), cols=ncol)
        t.style = "Table Grid"
        t.alignment = WD_TABLE_ALIGNMENT.CENTER
        t.autofit = False
        lens = [max(min(len(re.sub(r"[*`]", "", r[c])), 38) for r in rows) + 2 for c in range(ncol)]
        tot = sum(lens)
        widths = [Inches(MAX_W_IN * l / tot) for l in lens]
        for ci, w in enumerate(widths):
            t.columns[ci].width = w
        fs = 10 if ncol <= 5 else 9 if ncol <= 7 else 8.5
        numlike = re.compile(r"^[\s*\-−+]*[\d.,%]+[\s*]*$")
        for ri, r in enumerate(rows):
            tr = t.rows[ri]
            trPr = tr._tr.get_or_add_trPr()
            trPr.append(OxmlElement("w:cantSplit"))
            if ri == 0:
                trPr.append(OxmlElement("w:tblHeader"))
            for ci, cell_text in enumerate(r):
                cell = tr.cells[ci]
                cell.width = widths[ci]
                par = cell.paragraphs[0]
                set_spacing(par, after=1, before=1, line=1.0, keep_next=(len(rows) <= 20 and ri < len(rows) - 1))
                txt = resolve(cell_text, self.nums)
                if ri == 0:
                    par.alignment = WD_ALIGN_PARAGRAPH.CENTER
                    add_inline(par, txt, size=fs, bold=True)
                    shade(cell, "D9D9D9")
                else:
                    if numlike.match(txt) or ci == 0 and ncol > 1 and len(txt) <= 3:
                        par.alignment = WD_ALIGN_PARAGRAPH.CENTER
                    add_inline(par, txt, size=fs)
        spacer = self.doc.add_paragraph()
        set_spacing(spacer, after=4, line=1.0)

    def render(self, text):
        """Render one markdown-ish section body."""
        lines = text.split("\n")
        i, buf = 0, []

        def flush():
            if buf:
                self.body(" ".join(s.strip() for s in buf))
                buf.clear()

        while i < len(lines):
            ln = lines[i]
            s = ln.strip()
            if not s:
                flush()
            elif s.startswith("### "):
                flush(); self.h3(s[4:])
            elif s.startswith("## "):
                flush(); self.h2(s[3:])
            elif s.startswith("# "):
                flush(); self.h2(s[2:])
            elif s.startswith("```"):
                flush()
                j = i + 1
                blk = []
                while j < len(lines) and not lines[j].strip().startswith("```"):
                    blk.append(lines[j].rstrip())
                    j += 1
                self.pseudo(blk)
                i = j
            elif s.startswith("{{FIG"):
                flush()
                m = re.match(r"\{\{FIG\s+(\w+)\s*\|\s*(.*)\}\}$", s)
                if not m:
                    errors.append(f"bad FIG line: {s[:60]}")
                else:
                    self.figure(m.group(1), m.group(2))
            elif s.startswith("{{TABLE"):
                flush()
                m = re.match(r"\{\{TABLE\s+(\w+)\s*\|\s*(.*)\}\}$", s)
                if not m:
                    errors.append(f"bad TABLE line: {s[:60]}")
                    i += 1
                    continue
                j = i + 1
                while j < len(lines) and not lines[j].strip():
                    j += 1
                rows = []
                while j < len(lines) and lines[j].strip().startswith("|"):
                    cells = [c.strip() for c in lines[j].strip().strip("|").split("|")]
                    if not all(re.fullmatch(r":?-{2,}:?", c) for c in cells):
                        rows.append(cells)
                    j += 1
                if not rows:
                    errors.append(f"table {m.group(1)} has no rows")
                else:
                    self.table(m.group(1), m.group(2), rows)
                i = j - 1
            elif s.startswith("- "):
                flush(); self.bullet(s[2:])
            else:
                buf.append(s)
            i += 1
        flush()


# ---------------------------------------------------------------- front matter, refs, footer
def front_matter(doc, b):
    title = doc.add_paragraph()
    title.alignment = WD_ALIGN_PARAGRAPH.CENTER
    set_spacing(title, after=10, line=1.1)
    r = title.add_run(META["title"])
    r.font.size = Pt(16)
    r.bold = True

    names, nims = [], []
    letters = "abcdefghij"
    par = doc.add_paragraph()
    par.alignment = WD_ALIGN_PARAGRAPH.CENTER
    set_spacing(par, after=2, line=1.1)
    for n, a in enumerate(META["authors"]):
        par.add_run(a["name"])
        sup = par.add_run(letters[n])
        sup.font.superscript = True
        if n < len(META["authors"]) - 1:
            par.add_run(", ")
        nims.append(f"{letters[n]}{a['nim']}")
    par2 = doc.add_paragraph()
    par2.alignment = WD_ALIGN_PARAGRAPH.CENTER
    set_spacing(par2, after=2, line=1.1)
    add_inline(par2, ", ".join(nims), size=10)
    par3 = doc.add_paragraph()
    par3.alignment = WD_ALIGN_PARAGRAPH.CENTER
    set_spacing(par3, after=4, line=1.1)
    add_inline(par3, META["affiliation"], size=10, italic=True)
    rule = doc.add_paragraph()
    set_spacing(rule, after=4, line=1.0)
    bottom_border(rule)

    b.h1("Abstract")
    ab = read_section("abstract.md")
    kw = None
    for blk in [x.strip() for x in ab.split("\n\n") if x.strip()]:
        blk = resolve(blk.replace("\n", " "), b.nums)
        m = re.match(r"\*{0,2}(Background|Objective|Methods|Results|Conclusion)\s*:\*{0,2}\s*(.*)", blk, re.S)
        k = re.match(r"\*{0,3}Keywords\s*:\*{0,3}\s*(.*)", blk, re.S)
        if m:
            par = doc.add_paragraph(style="JISEBI Abstract text")
            par.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
            run = par.add_run(m.group(1) + ": ")
            run.bold = True
            add_inline(par, m.group(2))
        elif k:
            kw = k.group(1).strip()
        else:
            errors.append(f"abstract block not recognised: {blk[:50]}")
    if kw is None:
        errors.append("abstract.md has no Keywords line")
    else:
        if len([x for x in kw.split(";") if x.strip()]) > 5:
            errors.append("more than 5 keywords")
        par = doc.add_paragraph(style="JISEBI Abstract keywords")
        r = par.add_run("Keywords: ")
        r.bold = True
        r.italic = True
        r2 = par.add_run(kw)
        r2.italic = True
    rule2 = doc.add_paragraph()
    set_spacing(rule2, after=2, line=1.0)
    bottom_border(rule2)


def references(doc, b):
    b.h1("References")
    items = sorted((REFS[k] for k in cited), key=lambda r: re.sub(r"[^a-z0-9 ]", "", r["apa"].lower()))
    for r in items:
        par = doc.add_paragraph()
        par.alignment = WD_ALIGN_PARAGRAPH.LEFT
        set_spacing(par, after=4, line=1.0)
        par.paragraph_format.left_indent = Inches(0.4)
        par.paragraph_format.first_line_indent = Inches(-0.4)
        add_inline(par, r["apa"], size=10.5)
    return len(items)


def footer_page_numbers(doc):
    sec = doc.sections[0]
    par = sec.footer.paragraphs[0] if sec.footer.paragraphs else sec.footer.add_paragraph()
    par.alignment = WD_ALIGN_PARAGRAPH.CENTER
    run = par.add_run()
    for tag, txt in (("begin", None), (None, "PAGE"), ("end", None)):
        if tag:
            el = OxmlElement("w:fldChar")
            el.set(qn("w:fldCharType"), tag)
        else:
            el = OxmlElement("w:instrText")
            el.set(qn("xml:space"), "preserve")
            el.text = txt
        run._r.append(el)
    run.font.size = Pt(10)


def main():
    texts = {f: read_section(f) for _, fs in SECTIONS for f in fs}
    abstract = read_section("abstract.md")
    nums = number_pass(list(texts.values()))

    doc = Document(os.path.join(ROOT, "data", "template.docx"))
    body = doc.element.body
    sect = body.find(qn("w:sectPr"))
    for el in list(body):
        if el is not sect:
            body.remove(el)
    b = Builder(doc, nums)
    front_matter(doc, b)
    for heading, files in SECTIONS:
        b.h1(heading)
        for f in files:
            b.render(texts[f])
    n_refs = references(doc, b)
    footer_page_numbers(doc)
    # move sectPr to the end
    body.remove(sect)
    body.append(sect)
    doc.save(OUT)

    words = {f: len(re.findall(r"\w+", t)) for f, t in texts.items()}
    print("saved", OUT)
    print("figures:", b.fig_i, "tables:", b.tab_i, "cited refs:", n_refs)
    print("words:", words)
    unused = sorted(set(REFS) - set(cited))
    if unused:
        print("uncited refs (not printed in References):", unused)
    old = [k for k in cited if REFS[k]["year"] < 2021]
    print("cited refs older than 2021:", old)
    for w in warnings:
        print("WARN", w)
    for e in errors:
        print("ERROR", e)
    if n_refs < 30:
        print("ERROR fewer than 30 cited references")
    sys.exit(1 if errors else 0)


if __name__ == "__main__":
    main()
