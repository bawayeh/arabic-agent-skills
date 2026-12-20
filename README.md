# Arabic Agent Skills · مهارات عربية للذكاء الاصطناعي

Skills that teach AI agents (Claude, ChatGPT / Codex, Cursor, GitHub Copilot, Gemini CLI…) to work properly with Arabic: right-to-left text, connected letters, numbers, fonts and documents.

مهارات تعلّم وكلاء الذكاء الاصطناعي (كلود، شات جي بي تي وCodex، Cursor، Copilot، Gemini CLI وغيرها) التعامل الصحيح مع العربية: اتجاه النص من اليمين لليسار، وتشبيك الحروف، والأرقام، والخطوط، والمستندات.

All skills follow the open **[Agent Skills](https://agentskills.io)** format: each one is a folder with a `SKILL.md`, so the same folder works in every tool that supports the standard.

## Skills · المهارات

| Skill | What it does · ماذا تفعل |
|---|---|
| [`arabic-pdf-docs`](skills/arabic-pdf-docs) | Generate PDF & Word files with correct Arabic, with no disconnected or reversed letters and no boxes. Covers WeasyPrint, headless Chrome, python-docx, mPDF (PHP) and ReportLab, plus an automatic checker. · إنشاء ملفات PDF وWord بعربية سليمة: بلا حروف مقطّعة أو مقلوبة أو مربعات. |

More skills are coming: Arabic RTL web UI, number-to-words (التفقيط) and Hijri dates, Arabic search normalization, PHP on cPanel.

قريباً: واجهات الويب RTL، والتفقيط والتاريخ الهجري، وتطبيع البحث العربي، ونشر PHP على cPanel.

## Install · التثبيت

Download or clone the repo, then copy the skill folder you want:

```bash
git clone https://github.com/bawayeh/arabic-agent-skills.git
```

| Tool | Personal (all projects) | One project |
|---|---|---|
| Claude Code | `~/.claude/skills/arabic-pdf-docs/` | `.claude/skills/arabic-pdf-docs/` |
| OpenAI Codex CLI | `~/.codex/skills/arabic-pdf-docs/` | `.codex/skills/arabic-pdf-docs/` |
| GitHub Copilot | — | `.github/skills/arabic-pdf-docs/` |
| Cursor / others | see your tool's skills docs | |

**Claude.ai / Claude app:** zip the `arabic-pdf-docs` folder and upload it as a skill.

**ChatGPT and tools without skill support:** paste the contents of `SKILL.md` into the custom instructions or the project instructions.

Or use the community installer:

```bash
npx skills add bawayeh/arabic-agent-skills
```

## Quick test · تجربة سريعة

```bash
cd skills/arabic-pdf-docs
pip install weasyprint python-docx
python scripts/get_fonts.py
python scripts/html_to_pdf.py templates/invoice.html invoice.pdf
python scripts/check_arabic_pdf.py invoice.pdf
python scripts/docx_rtl.py demo.docx
```

Then ask your agent something like: *"Make me an Arabic invoice PDF for a trip to Istanbul"* or *"اعمل لي عرض سعر Word بالعربي"*. The skill loads automatically.

## Contributing · المساهمة

Issues and pull requests are welcome, especially real cases where an AI produced broken Arabic. Please include the tool, the library, and a screenshot.

نرحّب بالمشاكل والاقتراحات، وخاصة الحالات الحقيقية التي أخرج فيها الذكاء الاصطناعي عربية مكسورة.

## License

Code and docs: [MIT](LICENSE). The fonts downloaded by `get_fonts.py` (Amiri, Noto Naskh Arabic, Cairo) are under the SIL Open Font License 1.1 and are not stored in this repo.

---

Made by **Mohammad Albawayeh**.
