#!/usr/bin/env python3
"""Right-to-left helpers for python-docx (Arabic, Persian, Urdu, Hebrew).

python-docx does not set the bidi / complex-script properties Word needs for
Arabic. Import these helpers, or run this file to produce a demo:

    python docx_rtl.py demo.docx
"""
from __future__ import annotations

import sys

from docx import Document
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Pt

_ALIGN = {
    "start": WD_ALIGN_PARAGRAPH.LEFT,   # in a bidi paragraph LEFT means the start side (right)
    "end": WD_ALIGN_PARAGRAPH.RIGHT,
    "center": WD_ALIGN_PARAGRAPH.CENTER,
    "justify": WD_ALIGN_PARAGRAPH.JUSTIFY,
}

AR_DIGITS = str.maketrans("0123456789", "٠١٢٣٤٥٦٧٨٩")
WEST_DIGITS = str.maketrans("٠١٢٣٤٥٦٧٨٩۰۱۲۳۴۵۶۷۸۹", "01234567890123456789")


LRI, PDI = "\u2066", "\u2069"  # Unicode isolates: left-to-right isolate / pop


def ltr(text: str) -> str:
    """Protect a phone number, code, email or English phrase inside Arabic text.

    Without this, "+962 79 000 0000" can show as "0000 000 79 962+" in Word.
    """
    return f"{LRI}{text}{PDI}"


def to_arabic_digits(s: str) -> str:
    return str(s).translate(AR_DIGITS)


def to_western_digits(s: str) -> str:
    return str(s).translate(WEST_DIGITS)


def _set(parent, tag: str, **attrs):
    el = parent.find(qn(tag))
    if el is None:
        el = OxmlElement(tag)
        parent.append(el)
    for k, v in attrs.items():
        el.set(qn(k), str(v))
    return el


def _rpr_rtl(rpr, font: str | None, size_pt: float | None, bold: bool | None):
    if font:
        rfonts = _set(rpr, "w:rFonts")
        for k in ("w:ascii", "w:hAnsi", "w:cs", "w:eastAsia"):
            rfonts.set(qn(k), font)
    if bold is not None:
        for tag in ("w:b", "w:bCs"):
            el = _set(rpr, tag)
            if not bold:
                el.set(qn("w:val"), "0")
    if size_pt:
        half = str(int(round(size_pt * 2)))
        _set(rpr, "w:sz", **{"w:val": half})
        _set(rpr, "w:szCs", **{"w:val": half})
    _set(rpr, "w:rtl")
    _set(rpr, "w:lang", **{"w:bidi": "ar-SA"})


def make_paragraph_rtl(paragraph) -> None:
    ppr = paragraph._p.get_or_add_pPr()
    _set(ppr, "w:bidi")


def make_run_rtl(run, font: str | None = None, size_pt: float | None = None, bold: bool | None = None) -> None:
    _rpr_rtl(run._r.get_or_add_rPr(), font, size_pt, bold)


def set_document_rtl(doc, font: str = "Amiri", size_pt: float = 14) -> None:
    """Make the Normal style (and headings) RTL with an Arabic complex-script font."""
    for style_name in ["Normal", "Heading 1", "Heading 2", "Heading 3", "Title", "Table Grid"]:
        try:
            style = doc.styles[style_name]
        except KeyError:
            continue
        el = style.element
        rpr = el.get_or_add_rPr()
        _rpr_rtl(rpr, font, size_pt if style_name == "Normal" else None, None)
        if style_name != "Table Grid":
            ppr = el.get_or_add_pPr()
            _set(ppr, "w:bidi")
    for section in doc.sections:
        _set(section._sectPr, "w:bidi")


def add_rtl_paragraph(doc_or_cell, text: str, bold: bool = False, size_pt: float | None = None,
                      font: str | None = None, align: str = "start", style: str | None = None):
    p = doc_or_cell.add_paragraph(style=style) if style else doc_or_cell.add_paragraph()
    make_paragraph_rtl(p)
    p.alignment = _ALIGN[align]
    run = p.add_run(text)
    make_run_rtl(run, font=font, size_pt=size_pt, bold=bold)
    if bold:
        run.bold = True
    if size_pt:
        run.font.size = Pt(size_pt)
    return p


def add_rtl_table(doc, rows: list[list[str]], header: bool = True, style: str = "Table Grid",
                  font: str | None = None, size_pt: float | None = None):
    """rows[0][0] is shown in the RIGHTMOST column (natural Arabic order)."""
    table = doc.add_table(rows=len(rows), cols=max(len(r) for r in rows))
    try:
        table.style = style
    except Exception:  # noqa: BLE001 - style missing in custom templates
        pass
    _set(table._tbl.tblPr, "w:bidiVisual")
    for i, row in enumerate(rows):
        for j, value in enumerate(row):
            cell = table.cell(i, j)
            cell.paragraphs[0]._p.getparent().remove(cell.paragraphs[0]._p)
            add_rtl_paragraph(cell, str(value), bold=header and i == 0, font=font, size_pt=size_pt)
    return table


def _demo(path: str) -> None:
    doc = Document()
    set_document_rtl(doc, font="Amiri", size_pt=14)
    add_rtl_paragraph(doc, "عرض سعر رحلة إلى إسطنبول", bold=True, size_pt=22, align="center")
    add_rtl_paragraph(doc, "مدة الرحلة: ٥ أيام و٤ ليالٍ، شاملة الطيران والإقامة والإفطار.")
    add_rtl_paragraph(doc, f"للتواصل: {ltr('+962 79 000 0000')} — {ltr('info@example.com')}")
    add_rtl_table(doc, [
        ["البند", "التفاصيل", "السعر (دينار)"],
        ["الطيران", "عمّان ⇄ إسطنبول", "220"],
        ["الفندق", "٤ نجوم – ٤ ليالٍ", "180"],
        ["المجموع", "", "400"],
    ])
    add_rtl_paragraph(doc, "الأسعار للشخص الواحد في غرفة مزدوجة وتخضع للتوفر.", size_pt=11)
    doc.save(path)
    print(f"saved {path}")


if __name__ == "__main__":
    _demo(sys.argv[1] if len(sys.argv) > 1 else "demo_rtl.docx")
