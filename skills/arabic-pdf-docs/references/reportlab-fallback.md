# Fallback: ReportLab / FPDF / PIL (no shaping engine)

Use this only when the project is locked to a library that draws glyphs one by one (ReportLab canvas, fpdf2 without `set_text_shaping`, Pillow `ImageDraw` without libraqm). The result **looks** right, but the text inside the PDF is stored as presentation-form glyphs, so copy/paste and search will be wrong. Tell the user about this limit.

```bash
pip install arabic-reshaper python-bidi
```

```python
import arabic_reshaper
from bidi.algorithm import get_display
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.pdfgen import canvas

pdfmetrics.registerFont(TTFont("Amiri", "fonts/Amiri-Regular.ttf"))

def ar(text: str) -> str:
    """Shape (connect letters) THEN reorder for display. Call once, at draw time."""
    return get_display(arabic_reshaper.reshape(text))

c = canvas.Canvas("out.pdf")
c.setFont("Amiri", 16)
c.drawRightString(550, 800, ar("مرحبا بكم في السبيل للسياحة"))  # right-aligned!
c.save()
```

Rules:
- Order matters: **reshape first, then `get_display`**. If you swap them, the shaping is wrong.
- Call `ar()` exactly once per string. Calling it twice reverses the text back.
- Use `drawRightString` (or `TA_RIGHT` in Paragraph styles) because RTL text is anchored on the right.
- Line wrapping: wrap the **logical** text into lines first, then call `ar()` on each line. If you wrap after `get_display`, the line order is reversed.
- ReportLab `Paragraph` with mixed Arabic/English needs `ar()` on the whole paragraph text and `alignment=TA_RIGHT`. Long mixed paragraphs are fragile, so prefer the HTML route.

## Better alternatives inside the same libraries

- **fpdf2 ≥ 2.7**: `pdf.set_text_shaping(True)` uses HarfBuzz (via `uharfbuzz`) and needs no reshaper. Add the TTF with `pdf.add_font("Amiri", fname="fonts/Amiri-Regular.ttf")`.
- **Pillow**: install it with libraqm (`ImageFont.truetype(..., layout_engine=ImageFont.Layout.RAQM)`) and pass `direction="rtl"` to `draw.text`.
