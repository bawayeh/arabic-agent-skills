#!/usr/bin/env python3
"""Render an RTL/Arabic HTML file to PDF with correct shaping.

Engines:
  weasyprint (default) - pip install weasyprint
  chrome               - any installed Chrome/Chromium/Edge, uses --print-to-pdf

Usage:
    python html_to_pdf.py input.html output.pdf
    python html_to_pdf.py input.html output.pdf --engine chrome
    python html_to_pdf.py input.html output.pdf --base-url ./assets

Relative paths in the HTML (fonts, images, css) resolve against the HTML
file's folder unless --base-url is given.
"""
import argparse
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

CHROME_NAMES = [
    "google-chrome", "google-chrome-stable", "chromium", "chromium-browser",
    "chrome", "msedge", "microsoft-edge",
]
CHROME_PATHS = [
    r"C:\Program Files\Google\Chrome\Application\chrome.exe",
    r"C:\Program Files (x86)\Google\Chrome\Application\chrome.exe",
    r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe",
    "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome",
]


def find_chrome() -> str | None:
    for name in CHROME_NAMES:
        found = shutil.which(name)
        if found:
            return found
    for p in CHROME_PATHS:
        if Path(p).exists():
            return p
    return None


def render_weasyprint(src: Path, out: Path, base_url: str | None) -> None:
    try:
        from weasyprint import HTML
    except ImportError:
        sys.exit("WeasyPrint is not installed: pip install weasyprint  (or use --engine chrome)")
    HTML(filename=str(src), base_url=base_url or str(src.parent)).write_pdf(str(out))


def render_chrome(src: Path, out: Path) -> None:
    chrome = find_chrome()
    if not chrome:
        sys.exit("No Chrome/Chromium/Edge found. Install one or use --engine weasyprint")
    with tempfile.TemporaryDirectory() as profile:
        cmd = [
            chrome, "--headless=new", "--disable-gpu", "--no-sandbox",
            f"--user-data-dir={profile}", "--no-pdf-header-footer",
            "--run-all-compositor-stages-before-draw", "--virtual-time-budget=5000",
            f"--print-to-pdf={out.resolve()}", src.resolve().as_uri(),
        ]
        subprocess.run(cmd, check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, timeout=120)
    if not out.exists():
        sys.exit("Chrome did not produce a PDF")


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("html")
    ap.add_argument("pdf")
    ap.add_argument("--engine", choices=["weasyprint", "chrome"], default="weasyprint")
    ap.add_argument("--base-url", default=None)
    a = ap.parse_args()

    src, out = Path(a.html), Path(a.pdf)
    if not src.exists():
        sys.exit(f"not found: {src}")
    text = src.read_text(encoding="utf-8", errors="ignore").lower()
    if 'dir="rtl"' not in text and "direction: rtl" not in text and "direction:rtl" not in text:
        print("warning: no dir=\"rtl\" found - Arabic paragraphs may be aligned left", file=sys.stderr)
    if "@font-face" not in text:
        print("warning: no @font-face - the PDF will depend on system fonts (boxes on servers)", file=sys.stderr)

    out.parent.mkdir(parents=True, exist_ok=True)
    if a.engine == "weasyprint":
        render_weasyprint(src, out, a.base_url)
    else:
        render_chrome(src, out)
    print(f"saved {out} ({out.stat().st_size // 1024} KB)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
