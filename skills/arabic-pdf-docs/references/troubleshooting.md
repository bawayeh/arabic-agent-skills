# Troubleshooting Arabic documents

## Rendering

| Problem | Check | Fix |
|---|---|---|
| `ا ل س ل ا م` (disconnected) | Which library draws the text? | Use WeasyPrint, Chrome, mPDF (`useOTL`) or fpdf2 with `set_text_shaping(True)` |
| `مالسلا` (reversed letters) | Is there `[::-1]` or `get_display` together with an engine that already does bidi? | Remove the manual reversal |
| Lines in a paragraph come out in reverse order | Text was wrapped after `get_display` | Wrap first, then reorder each line (fallback only) |
| Boxes □ | `pdffonts file.pdf`: is an Arabic font listed? | Add `@font-face` with Amiri/Noto Naskh. Install fonts in Docker images |
| Lam-alef `لا` shows as `ل ا` | Font or shaper without ligatures | Amiri / Noto Naskh + a real shaper |
| Diacritics (ـَـُـِـّ) overlap or float | Font without mark positioning | Amiri has the best mark support |
| Kashida/justify looks broken | `text-align: justify` in WeasyPrint | Use `text-align: start`, or mPDF with `useKashida` |
| Page numbers in English in an Arabic doc | Default counter style | CSS: `content: counter(page, arabic-indic)` |

## Layout

- **Table columns reversed**: with `dir="rtl"` the first `<td>` is already on the right. Remove any manual reversal of the columns.
- **Icons and arrows point the wrong way**: in RTL, "next" points left (←). Mirror directional icons with `transform: scaleX(-1)` and use `[dir=rtl]` selectors.
- **Margins on the wrong side**: replace `margin-left`/`padding-right` with `margin-inline-start`/`padding-inline-end` (WeasyPrint and Chrome support these; mPDF does not).
- **Mixed text such as `Q-2026-0142` gets scrambled**: wrap it in `<bdi>` or `<span dir="ltr">`.
- **Parentheses flipped `)مثال(`**: this happens when the paragraph is LTR but the content is Arabic. Set `dir="rtl"` on the container. Don't fix it by swapping the parentheses.

## Environment

- **Docker / Linux server**: `apt-get install -y fonts-noto-core fonts-hosny-amiri` or ship TTFs with the app. WeasyPrint needs `libpango-1.0-0 libpangoft2-1.0-0` (Debian/Ubuntu).
- **Windows**: `pip install weasyprint` needs the GTK runtime (see the WeasyPrint docs). The quickest path is `--engine chrome`, because Chrome or Edge is already installed.
- **LibreOffice conversion (docx → pdf) shows boxes**: the font is not installed. Copy the TTFs to `~/.fonts` and run `fc-cache -f`.
- **Headless Chrome on a server**: add `--no-sandbox` when running as root (the script does this).

## Verify

```bash
python scripts/check_arabic_pdf.py out.pdf
pdftoppm -png -r 80 -f 1 -l 1 out.pdf page   # then look at page-1.png
```
