#!/usr/bin/env python3
"""Automatic checks for Arabic text in a generated PDF.

    python check_arabic_pdf.py file.pdf

Checks:
  1. fonts are embedded (otherwise other machines show boxes)
  2. the text extracts as real Arabic letters, not "presentation forms"
     (a sign the text was reshaped by hand - not searchable or copyable)
  3. the word order is not reversed (heuristic: Arabic words usually START with
     "ال"; reversed text has many words ENDING with "لا")
  4. no replacement characters (U+FFFD) in the text

It CANNOT see disconnected letters drawn by a library without shaping
(the extracted text looks fine). Always render a page and look at it.

Uses poppler (pdffonts/pdftotext) when installed, otherwise pypdf.
Exit code 0 = passed, 1 = problems found. Always look at a rendered page too.
"""
import re
import shutil
import subprocess
import sys

ARABIC = re.compile(r"[\u0600-\u06FF]")
PRES_FORMS = re.compile(r"[\uFB50-\uFDFF\uFE70-\uFEFF]")
WORD = re.compile(r"[\u0600-\u06FF\uFB50-\uFDFF\uFE70-\uFEFF]+")


def extract_text(path: str) -> str:
    if shutil.which("pdftotext"):
        return subprocess.run(["pdftotext", "-enc", "UTF-8", path, "-"], capture_output=True, text=True).stdout
    try:
        from pypdf import PdfReader
    except ImportError:
        sys.exit("Need poppler-utils (pdftotext) or: pip install pypdf")
    return "\n".join(page.extract_text() or "" for page in PdfReader(path).pages)


def font_report(path: str) -> list[tuple[str, bool]]:
    fonts = []
    if shutil.which("pdffonts"):
        out = subprocess.run(["pdffonts", path], capture_output=True, text=True).stdout.splitlines()[2:]
        for line in out:
            parts = line.split()
            if len(parts) >= 5:
                # columns: name type [encoding] emb sub uni object ID
                yes_no = [p for p in parts if p in ("yes", "no")]
                fonts.append((parts[0], bool(yes_no) and yes_no[0] == "yes"))
        return fonts
    try:
        from pypdf import PdfReader
    except ImportError:
        return fonts
    for page in PdfReader(path).pages:
        res = page.get("/Resources") or {}
        for f in (res.get("/Font") or {}).values():
            f = f.get_object()
            desc = f.get("/FontDescriptor")
            if desc is None and "/DescendantFonts" in f:
                desc = f["/DescendantFonts"][0].get_object().get("/FontDescriptor")
            desc = desc.get_object() if desc is not None else {}
            emb = any(k in desc for k in ("/FontFile", "/FontFile2", "/FontFile3"))
            fonts.append((str(f.get("/BaseFont")), emb))
    return fonts


def main() -> int:
    if len(sys.argv) != 2:
        print(__doc__)
        return 2
    path = sys.argv[1]
    problems, warnings, notes = [], [], []

    fonts = font_report(path)
    standard14 = ("Helvetica", "Times", "Courier", "Symbol", "ZapfDingbats")
    not_emb = sorted({n for n, e in fonts if not e and not n.lstrip("/").startswith(standard14)})
    if not_emb:
        problems.append(f"fonts not embedded: {', '.join(not_emb)}")
    elif fonts:
        notes.append(f"{len(set(n for n, _ in fonts))} font(s), all embedded")

    text = extract_text(path)
    ar = len(ARABIC.findall(text))
    pf = len(PRES_FORMS.findall(text))
    notes.append(f"Arabic letters: {ar}, presentation-form glyphs: {pf}")
    if ar == 0 and pf == 0:
        problems.append("no Arabic text could be extracted (missing glyphs, text drawn as images, or no Arabic at all)")
    if pf > max(5, ar * 0.2):
        warnings.append("text uses Arabic presentation forms -> it was reshaped manually; "
                        "copy/search will break. Prefer WeasyPrint/Chrome/mPDF.")
    if "\uFFFD" in text:
        problems.append("replacement characters (U+FFFD) found -> some glyphs are missing from the font")

    words = WORD.findall(text)
    starts = sum(w.startswith("ال") for w in words)
    ends = sum(w.endswith("لا") and len(w) > 3 for w in words)
    if len(words) >= 8:
        notes.append(f"words starting with 'ال': {starts}, ending with 'لا': {ends}")
        if ends > starts and ends >= 3:
            problems.append("text looks REVERSED (many words end with 'لا') -> bidi applied twice or "
                            "string reversed manually")

    for n in notes:
        print("info   ", n)
    for w in warnings:
        print("WARN   ", w)
    for p in problems:
        print("PROBLEM", p)
    print("RESULT ", "FAIL" if problems else "PASS (still look at a rendered page)")
    return 1 if problems else 0


if __name__ == "__main__":
    sys.exit(main())
