# -*- coding: utf-8 -*-
"""Draw the app icon (no external asset): web/icon.ico + web/icon.png.

Requires Pillow (already present in the bundled runtime).
"""
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

HERE = Path(__file__).resolve().parent
WEB = HERE.parent / "web"


def _font(size: int):
    for name in ("consolab.ttf", "msyhbd.ttc", "arialbd.ttf"):
        try:
            return ImageFont.truetype(str(Path("C:/Windows/Fonts") / name), size)
        except Exception:
            continue
    return ImageFont.load_default()


def main() -> int:
    s = 256
    im = Image.new("RGBA", (s, s), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.rounded_rectangle((3, 3, s - 4, s - 4), radius=56, fill="#231f18")
    d.rounded_rectangle((14, 14, s - 15, s - 15), radius=46, outline="#b8a37c", width=4)
    f = _font(118)
    box = d.textbbox((0, 0), "H3", font=f)
    tw, th = box[2] - box[0], box[3] - box[1]
    d.text(((s - tw) / 2 - box[0], (s - th) / 2 - box[1] - 16), "H3", font=f, fill="#e9dcc1")
    d.rounded_rectangle((66, 198, 190, 210), radius=6, fill="#b0452b")
    im.save(WEB / "icon.png")
    im.save(WEB / "icon.ico", sizes=[(16, 16), (24, 24), (32, 32), (48, 48), (64, 64), (128, 128), (256, 256)])
    print("wrote", WEB / "icon.ico")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
