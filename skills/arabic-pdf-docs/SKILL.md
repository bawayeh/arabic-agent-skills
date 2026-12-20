---
name: arabic-pdf-docs
description: Generate PDF and Word (.docx) files with correct Arabic text - connected letters, right-to-left order, proper fonts, mixed Arabic/English/numbers. Use whenever creating or fixing a PDF, invoice, report, certificate, contract or Word document that contains Arabic (or Persian/Urdu), or when Arabic appears as disconnected, reversed, or boxes (tofu) in a generated file. Covers Python (WeasyPrint, python-docx, ReportLab), PHP (mPDF) and headless Chrome.
license: MIT
---

# Arabic PDF & DOCX

Most broken Arabic documents come from one of three mistakes:

1. **No shaping engine** — the library draws each letter in its isolated form, so the text appears disconnected: `ا ل س ل ا م` instead of `السلام`.
2. **No bidi (right-to-left) handling** — the letters are connected but the word or line order is reversed, or numbers and English words jump to the wrong side.
3. **No Arabic glyphs in the font** — the text shows as boxes (□□□) or blank.

The fix is to choose a tool that does shaping and bidi for you, and to embed a real Arabic font. Do not reshape text by hand unless the tool truly cannot do it (see the ReportLab section).

## Decision table

| Situation | Use | Why |
|---|---|---|
| Any new PDF from Python (invoice, report, certificate) | **HTML + CSS → WeasyPrint** (`scripts/html_to_pdf.py`) | HarfBuzz shaping + full bidi, the text stays searchable and copyable |
| WeasyPrint cannot be installed | **Headless Chrome** `--print-to-pdf` (same script, `--engine chrome`) | Same HTML, perfect shaping |
| PHP project (Laravel, plain PHP, cPanel) | **mPDF** → `references/php-mpdf.md` | Pure PHP, works on shared hosting |
| Word document | **python-docx + RTL helpers** (`scripts/docx_rtl.py`) | Sets `w:bidi`, `w:rtl` and complex-script fonts, which python-docx does not do on its own |
| Existing ReportLab / FPDF code that cannot be replaced | `arabic-reshaper` + `python-bidi` → `references/reportlab-fallback.md` | Last resort, see its limitations |

## Workflow

1. **Get a font.** Run `python scripts/get_fonts.py` → downloads Amiri, Noto Naskh Arabic and Cairo (all SIL OFL) into `./fonts/`. Never rely on system fonts: servers usually have none with Arabic.
2. **Write HTML**, not drawing calls. Start from `templates/invoice.html`. Rules:
   - `<html lang="ar" dir="rtl">`
   - `@font-face` that points at the font file, and `font-family` on `body`
   - Use logical CSS properties: `margin-inline-start`, `padding-inline-end`, `text-align: start`. Never use `left`/`right` for text flow.
   - Wrap Latin text, emails, phone numbers, codes and URLs in `<span dir="ltr">…</span>` or `<bdi>…</bdi>`, otherwise `+962 79 000 0000` can come out as `0000 000 79 962+`.
   - Tables: with `dir="rtl"` the first column appears on the right. Do not reverse the cells yourself.
3. **Render**: `python scripts/html_to_pdf.py input.html output.pdf` (add `--engine chrome` if needed).
4. **Verify**: `python scripts/check_arabic_pdf.py output.pdf`. It checks that fonts are embedded, that the text extracts as real Arabic (not presentation forms or reversed text), and that there are no missing glyphs. Then open page 1 as an image (`pdftoppm -png -r 80 -f 1 -l 1 output.pdf page`) and look at it. A checker cannot see visual problems.

## Word (.docx)

python-docx creates left-to-right paragraphs by default, and Word then shows the Arabic right-aligned at best, with punctuation on the wrong side. Use the helpers:

```python
from docx import Document
from docx_rtl import set_document_rtl, add_rtl_paragraph, add_rtl_table, ltr

doc = Document()
set_document_rtl(doc, font="Amiri", size_pt=14)          # default style: RTL + cs font
add_rtl_paragraph(doc, "عرض سعر رحلة", bold=True, size_pt=20, align="center")
add_rtl_paragraph(doc, "السعر: 450 دينار للشخص")
add_rtl_paragraph(doc, f"للتواصل: {ltr('+962 79 000 0000')}")  # ltr() = Unicode isolate, stops "962+"
add_rtl_table(doc, [["البند", "السعر"], ["فندق", "300"]])
doc.save("out.docx")
```

What the helpers set (if you must write it by hand):
- paragraph `<w:bidi/>`, which makes the paragraph RTL (right alignment follows from it)
- run `<w:rtl/>`, which marks the run as RTL
- `<w:rFonts w:cs="Amiri"/>` + `<w:szCs>`, because Word uses the **complex-script** font and size for Arabic and ignores the normal `font.name`/`font.size`
- `<w:bCs/>`, because bold on Arabic needs the complex-script bold flag
- table `<w:bidiVisual/>`, which puts the first column on the right

To get a PDF from the docx: `soffice --headless --convert-to pdf out.docx` (the font must be installed or in `~/.fonts`).

## Numbers and mixed text

- Western digits (123) and Arabic-Indic digits (١٢٣) both shape correctly; choose one and stay consistent. `scripts/docx_rtl.py` has `to_arabic_digits()` / `to_western_digits()`.
- A percentage or currency next to Arabic: write `٪15` or `15%` inside `<span dir="ltr">` if it flips.
- Keep phone numbers, IBANs, booking codes and dates like `2026-12-20` in LTR spans.

## Common failures → fix

| Symptom | Cause | Fix |
|---|---|---|
| Letters disconnected | Library has no shaping (FPDF, old TCPDF, ReportLab, PIL) | Switch to WeasyPrint/Chrome/mPDF, or reshape (fallback) |
| Words in reverse order | Text was reshaped **and** reversed twice, or the tool reverses already-RTL text | Remove manual `[::-1]` / `get_display`; let the engine do bidi |
| Boxes □□□ | Font has no Arabic glyphs | Embed Amiri/Noto Naskh via `@font-face` |
| Copying text from PDF gives gibberish | Text was drawn as presentation forms (reshaper) | Use an engine with real shaping |
| Numbers on the wrong side | Neutral characters between RTL and LTR runs | Wrap in `<bdi>` / `dir="ltr"` |
| Bold Arabic not bold in Word | Missing `w:bCs` | Use `add_rtl_paragraph(..., bold=True)` |
| Tashkeel (diacritics) overlaps | Weak font | Use Amiri or Noto Naskh |

More: `references/troubleshooting.md`.

## Files

- `scripts/get_fonts.py`: downloads OFL Arabic fonts
- `scripts/html_to_pdf.py`: HTML → PDF (WeasyPrint or headless Chrome)
- `scripts/docx_rtl.py`: RTL helpers for python-docx (importable + CLI demo)
- `scripts/check_arabic_pdf.py`: automatic checks on a generated PDF
- `templates/invoice.html`: RTL invoice/quotation template
- `references/php-mpdf.md`: PHP / mPDF setup, including cPanel shared hosting
- `references/reportlab-fallback.md`: when you are stuck with ReportLab/FPDF
- `references/troubleshooting.md`: longer list of problems
