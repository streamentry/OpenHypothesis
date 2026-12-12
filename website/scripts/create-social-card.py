"""Regenerate the precise typographic share card. Requires Pillow, only for editing.

The resulting PNG is committed; ordinary site builds require only npm dependencies.
Font family fallbacks are deliberate so no remote font service is needed.
"""
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parents[1]
image = Image.new("RGB", (1200, 630), "#f7f6ef")
draw = ImageDraw.Draw(image)


def font(filename, size):
    candidates = [
        Path("/usr/share/fonts/truetype/dejavu") / filename,
        Path("/usr/share/fonts/dejavu") / filename,
    ]
    for candidate in candidates:
        if candidate.exists():
            return ImageFont.truetype(str(candidate), size)
    return ImageFont.truetype(filename, size)


draw.rectangle((0, 0, 15, 629), fill="#183b35")
draw.text((90, 100), "OpenHypothesis", font=font("DejaVuSans-Bold.ttf", 28), fill="#183b35", anchor="ls")
draw.text((90, 265), "Open questions.", font=font("DejaVuSerif.ttf", 78), fill="#183b35", anchor="ls")
draw.text((90, 355), "Visible evidence.", font=font("DejaVuSerif-Italic.ttf", 78), fill="#255b45", anchor="ls")
draw.line((90, 430, 1110, 430), fill="#c6d1c5", width=2)
draw.text((90, 490), "Independent, AI-assisted research in biology and aging.", font=font("DejaVuSans.ttf", 26), fill="#52625d", anchor="ls")
draw.text((90, 540), "Traceable sources · Testable claims · Explicit uncertainty", font=font("DejaVuSans.ttf", 20), fill="#52625d", anchor="ls")
draw.ellipse((936, 186, 1064, 314), outline="#183b35", width=5)
draw.arc((986, 186, 1114, 314), start=270, end=90, fill="#183b35", width=5)
draw.ellipse((1039, 175, 1061, 197), fill="#255b45")
image.save(ROOT / "public" / "og-default.png", optimize=True)
print("Created 1200×630 PNG share card")
