#!/usr/bin/env python3
"""Download free (SIL OFL) Arabic fonts into ./fonts (or a folder you choose).

Usage:
    python get_fonts.py            # -> ./fonts
    python get_fonts.py my/fonts   # -> my/fonts
"""
import sys
import urllib.request
from pathlib import Path

BASE = "https://raw.githubusercontent.com/google/fonts/main/ofl"
FONTS = {
    # file name               : path in google/fonts
    "Amiri-Regular.ttf":       "amiri/Amiri-Regular.ttf",
    "Amiri-Bold.ttf":          "amiri/Amiri-Bold.ttf",
    "NotoNaskhArabic.ttf":     "notonaskharabic/NotoNaskhArabic%5Bwght%5D.ttf",
    "Cairo.ttf":               "cairo/Cairo%5Bslnt%2Cwght%5D.ttf",
}


def main() -> int:
    dest = Path(sys.argv[1] if len(sys.argv) > 1 else "fonts")
    dest.mkdir(parents=True, exist_ok=True)
    ok = True
    for name, path in FONTS.items():
        target = dest / name
        if target.exists() and target.stat().st_size > 10_000:
            print(f"exists  {target}")
            continue
        try:
            urllib.request.urlretrieve(f"{BASE}/{path}", target)
            if target.stat().st_size < 10_000 or target.read_bytes()[:4] not in (b"\x00\x01\x00\x00", b"true", b"OTTO"):
                raise ValueError("downloaded file is not a font")
            print(f"saved   {target} ({target.stat().st_size // 1024} KB)")
        except Exception as exc:  # noqa: BLE001
            ok = False
            target.unlink(missing_ok=True)
            print(f"FAILED  {name}: {exc}", file=sys.stderr)
    print("\nLicense: SIL Open Font License 1.1 - free to embed in PDFs and ship with apps.")
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
