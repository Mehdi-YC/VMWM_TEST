#!/usr/bin/env python3
"""Build screenshots/creativity/theme-cycle.gif from the creativity screenshots.

Cycles desktop + lock screen frames for all 5 themes (960x600, labelled).
Run: python3 creativity/make-gif.py   (Pillow only, already used by the lab)
"""
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

LAB = Path(__file__).resolve().parent.parent
SHOTS = LAB / "screenshots" / "creativity"
OUT = SHOTS / "theme-cycle.gif"
THEMES = [
    ("hacker", "HACKER", (0, 255, 102), (2, 6, 4)),
    ("bw", "B&W", (255, 255, 255), (5, 5, 5)),
    ("simple", "SIMPLE", (79, 124, 168), (255, 255, 255)),
    ("old-era", "OLD ERA", (255, 179, 71), (23, 18, 43)),
    ("playful", "PLAYFUL", (224, 104, 154), (255, 248, 240)),
    ("the", "THE", (240, 179, 91), (7, 10, 20)),
]
W, H = 960, 600


def label_font(size):
    for p in (
        "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
        "/usr/share/fonts/dejavu-sans-fonts/DejaVuSans-Bold.ttf",
        "/usr/share/fonts/TTF/DejaVuSans-Bold.ttf",
    ):
        if Path(p).exists():
            return ImageFont.truetype(p, size)
    return ImageFont.load_default()


def add_badge(img, text, fg, bg):
    d = ImageDraw.Draw(img, "RGBA")
    font = label_font(20)
    tw = d.textlength(text, font=font)
    pad_x, pad_y = 12, 6
    x, y = 16, H - 16 - 34
    d.rounded_rectangle([x, y, x + tw + pad_x * 2, y + 34], radius=4, fill=bg + (220,), outline=fg + (220,), width=1)
    d.text((x + pad_x, y + pad_y), text, font=font, fill=fg + (255,))
    return img


def main():
    frames, durations = [], []
    for name, title, fg, bg in THEMES:
        desk = SHOTS / f"{name}.png"
        lock = SHOTS / f"lockscreen-{name}.png"
        if not desk.exists():
            raise SystemExit(f"missing {desk}")
        im = Image.open(desk).convert("RGB").resize((W, H), Image.Resampling.LANCZOS)
        frames.append(add_badge(im.convert("RGBA"), f"Hyprland · {title}", fg, bg).convert("P", palette=Image.Palette.ADAPTIVE, colors=256))
        durations.append(1800)
        if lock.exists():
            im = Image.open(lock).convert("RGB").resize((W, H), Image.Resampling.LANCZOS)
            frames.append(add_badge(im.convert("RGBA"), f"Lock screen · {title}", fg, bg).convert("P", palette=Image.Palette.ADAPTIVE, colors=256))
            durations.append(1300)
    frames[0].save(OUT, save_all=True, append_images=frames[1:], duration=durations, loop=0, optimize=True, disposal=2)
    print(f"wrote {OUT} ({OUT.stat().st_size / 1024:.0f} KiB, {len(frames)} frames)")


if __name__ == "__main__":
    main()
