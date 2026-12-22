#!/usr/bin/env python3
"""Generate the VMWM creativity Hyprland themes (assets + configs).

Host-side only, no extra packages: uses Pillow to draw the 5 wallpapers and
writes every theme's config files under creativity/themes/<name>/.

Themes: hacker, bw, simple, old-era, aurora, sakura, solstice, atelier,
islands, lagoon, paper, folio, aubergine, luna, mica, aqua
Run:  python3 creativity/build-assets.py
"""
from __future__ import annotations

import json
import math
import random
import subprocess
from pathlib import Path

from PIL import Image, ImageDraw, ImageFilter, ImageFont

ROOT = Path(__file__).resolve().parent
THEMES = ROOT / "themes"
W, H = 1280, 800


# --------------------------------------------------------------------------- #
# helpers
# --------------------------------------------------------------------------- #
def font_path(pattern: str):
    try:
        out = subprocess.check_output(["fc-match", "-f", "%{file}", pattern], text=True).strip()
        if out:
            return out
    except Exception:
        pass
    return "/usr/share/fonts/truetype/dejavu/DejaVuSansMono.ttf"


def hex_rgba(h: str, a: int = 255):
    h = h.lstrip("#")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16), a)


def vgrad(size, stops):
    """Vertical gradient. stops: [(pos 0..1, '#rrggbb'), ...]"""
    w, h = size
    img = Image.new("RGB", size)
    px = img.load()
    cols = [hex_rgba(s[1])[:3] for s in stops]
    for y in range(h):
        t = y / max(1, h - 1)
        c = cols[-1]
        for i in range(len(stops) - 1):
            p0, p1 = stops[i][0], stops[i + 1][0]
            if p0 <= t <= p1:
                f = (t - p0) / max(1e-6, p1 - p0)
                c = tuple(int(cols[i][k] + (cols[i + 1][k] - cols[i][k]) * f) for k in range(3))
                break
        for x in range(w):
            px[x, y] = c
    return img


# --------------------------------------------------------------------------- #
# wallpapers
# --------------------------------------------------------------------------- #
def wall_hacker(path: Path):
    random.seed(1337)
    img = Image.new("RGB", (W, H), (2, 6, 4))
    draw = ImageDraw.Draw(img, "RGBA")
    # faint grid
    for x in range(0, W, 32):
        draw.line([(x, 0), (x, H)], fill=(0, 255, 102, 10))
    for y in range(0, H, 32):
        draw.line([(0, y), (W, y)], fill=(0, 255, 102, 10))

    mono = ImageFont.truetype(font_path("DejaVu Sans Mono:bold"), 14)
    glyphs = "01010101ABCDEF0123456789abcdef<>[]{}#$%&*+=?/\\|~^"
    cell_w, cell_h = 16, 18
    cols = W // cell_w
    for c in range(cols):
        r = random.Random(1337 + c * 17)
        n = r.randint(8, 34)
        start = r.randint(-12, H // cell_h)
        x = c * cell_w + 2
        for i in range(n):
            y = (start + i) * cell_h
            if y < -cell_h or y > H:
                continue
            ch = r.choice(glyphs)
            if i == 0:
                col = (215, 255, 230, 240)          # bright head
            elif i < 3:
                col = (0, 255, 102, 235)
            else:
                fade = max(0.08, 1.0 - i / n)
                col = (0, int(190 + 50 * fade), int(80 * fade + 30), int(210 * fade))
            draw.text((x, y), ch, font=mono, fill=col)

    # terminal-style prompt block
    big = ImageFont.truetype(font_path("DejaVu Sans Mono:bold"), 30)
    small = ImageFont.truetype(font_path("DejaVu Sans Mono"), 17)
    draw.rectangle([72, 560, 690, 690], fill=(2, 10, 6, 205), outline=(0, 255, 102, 170), width=1)
    draw.text((94, 578), "root@vmwm:~# ./themes --hacker", font=small, fill=(0, 255, 102, 235))
    draw.text((94, 610), "SYSTEM OWNED", font=big, fill=(185, 255, 213, 240))
    draw.text((94, 656), "> access granted _", font=small, fill=(0, 255, 180, 220))

    # scanlines + vignette
    for y in range(0, H, 3):
        draw.line([(0, y), (W, y)], fill=(0, 0, 0, 36))
    vig = Image.new("L", (W, H), 0)
    vd = ImageDraw.Draw(vig)
    vd.ellipse([-260, -200, W + 260, H + 220], fill=255)
    vig = vig.filter(ImageFilter.GaussianBlur(170))
    dark = Image.new("RGB", (W, H), (0, 0, 0))
    img = Image.composite(img, dark, vig)
    img.save(path, optimize=True)


def wall_bw(path: Path):
    random.seed(42)
    img = Image.new("RGB", (W, H), (6, 6, 6))
    draw = ImageDraw.Draw(img, "RGBA")
    cx, cy = 760, 400
    # op-art concentric squares with alternating stroke weights
    for i in range(44):
        half = 12 + i * 19
        w = 1 + (i % 4) * 2
        shade = 255 if i % 3 else 150
        draw.rectangle([cx - half, cy - half * 0.72, cx + half, cy + half * 0.72],
                       outline=(shade, shade, shade, 220), width=w)
    # solid white disc + black horizon cut for contrast
    draw.ellipse([cx - 92, cy - 92, cx + 92, cy + 92], fill=(250, 250, 250, 255))
    draw.rectangle([0, 560, W, 566], fill=(255, 255, 255, 230))
    # halftone dot field on the left
    for gy in range(80, 760, 14):
        for gx in range(50, 420, 14):
            d = math.hypot(gx - 210, gy - 380)
            rad = max(0.0, 4.4 - d / 62.0)
            if rad > 0.3:
                draw.ellipse([gx - rad, gy - rad, gx + rad, gy + rad], fill=(240, 240, 240, 210))
    # film grain
    px = img.load()
    for _ in range(120000):
        x, y = random.randrange(W), random.randrange(H)
        v = max(0, min(255, px[x, y][0] + random.randint(-14, 14)))
        px[x, y] = (v, v, v)
    img.save(path, optimize=True)


def wall_simple(path: Path):
    img = vgrad((W, H), [(0.0, "#f9fafb"), (0.55, "#f1f4f7"), (1.0, "#e7edf2")]).convert("RGBA")
    overlay = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    od = ImageDraw.Draw(overlay)
    od.ellipse([760, -160, 1500, 560], fill=(120, 156, 186, 36))
    od.ellipse([-220, 520, 460, 1100], fill=(143, 180, 160, 32))
    od.ellipse([500, 180, 940, 620], fill=(255, 255, 255, 90))
    overlay = overlay.filter(ImageFilter.GaussianBlur(58))
    img.alpha_composite(overlay)
    draw = ImageDraw.Draw(img, "RGBA")
    # thin arcs + horizon
    draw.arc([620, 140, 1220, 740], 200, 340, fill=(91, 124, 153, 110), width=2)
    draw.arc([660, 180, 1180, 700], 200, 340, fill=(91, 124, 153, 60), width=2)
    draw.line([(80, 638), (1200, 638)], fill=(117, 136, 154, 90), width=1)
    draw.ellipse([682, 284, 742, 344], fill=(91, 124, 153, 170))
    # quiet text block
    f1 = ImageFont.truetype(font_path("DejaVu Sans:bold"), 54)
    f2 = ImageFont.truetype(font_path("DejaVu Sans"), 21)
    draw.text((84, 380), "less, but better.", font=f1, fill=(54, 70, 86, 220))
    draw.text((88, 462), "calm surfaces · clear focus · nothing extra", font=f2, fill=(104, 122, 139, 210))
    # subtle paper noise
    px = img.convert("RGB").load()
    r = random.Random(7)
    for _ in range(60000):
        x, y = r.randrange(W), r.randrange(H)
        c = px[x, y]
        d = r.randint(-4, 4)
        px[x, y] = tuple(max(0, min(255, c[k] + d)) for k in range(3))
    img.convert("RGB").save(path, optimize=True)


def wall_old_era(path: Path):
    """320x200 pixel-art dusk castle, upscaled x4 nearest (crisp pixels)."""
    random.seed(1987)
    w, h = 320, 200
    img = Image.new("RGB", (w, h), (20, 22, 56))
    px = img.load()

    def rect(x0, y0, x1, y1, c):
        for y in range(max(0, y0), min(h, y1)):
            for x in range(max(0, x0), min(w, x1)):
                px[x, y] = c

    # banded dusk sky
    stops = [(0, (24, 26, 70)), (28, (37, 42, 96)), (55, (66, 78, 140)),
             (82, (120, 126, 174)), (104, (198, 158, 150)), (122, (240, 190, 142)),
             (132, (226, 156, 128)), (140, (72, 82, 132)), (200, (18, 24, 52))]
    for y in range(h):
        c = stops[-1][1]
        for i in range(len(stops) - 1):
            if stops[i][0] <= y <= stops[i + 1][0]:
                f = (y - stops[i][0]) / max(1, stops[i + 1][0] - stops[i][0])
                c = tuple(int(stops[i][1][k] + (stops[i + 1][1][k] - stops[i][1][k]) * f) for k in range(3))
                break
        for x in range(w):
            px[x, y] = c

    # stars
    for _ in range(90):
        x, y = random.randint(0, w - 1), random.randint(0, 70)
        px[x, y] = random.choice([(255, 255, 255), (214, 228, 255), (255, 236, 200)])

    # pixel clouds
    for cx, cy, cw, c in [(38, 34, 46, (160, 178, 214)), (48, 42, 30, (204, 216, 236)),
                          (214, 26, 54, (150, 168, 208)), (232, 33, 30, (208, 220, 240)),
                          (270, 56, 36, (172, 186, 220))]:
        rect(cx, cy, cx + cw, cy + 3, c)
        rect(cx + 6, cy - 3, cx + cw - 8, cy, c)

    # pixel moon with halo
    for r, col in [(16, (238, 206, 170)), (14, (255, 228, 186)), (11, (255, 244, 214))]:
        for y in range(-r, r + 1):
            for x in range(-r, r + 1):
                if x * x + y * y <= r * r and 0 <= 248 + x < w and 0 <= 34 + y < h:
                    px[248 + x, 34 + y] = col

    # far mountains
    def ridge(base, amp, seed, col, step=4):
        r = random.Random(seed)
        ph = r.uniform(0, 6)
        prev = None
        for x in range(0, w + step, step):
            yy = int(base - amp * (0.55 * math.sin(x / 43.0 + ph) + 0.3 * math.sin(x / 17.0 + ph * 2) + 0.15 * math.sin(x / 8.0)))
            if prev is not None:
                rect(x - step, yy, x, base + 40, col)
            prev = yy

    ridge(112, 26, 3, (56, 70, 122))
    ridge(122, 18, 9, (40, 52, 98))
    # snow caps on far ridge
    for x in range(0, w, 9):
        yy = int(112 - 26 * (0.55 * math.sin(x / 43.0 + 0.8) + 0.3 * math.sin(x / 17.0 + 1.6)))
        rect(x, yy, x + 3, yy + 2, (226, 232, 246))

    # waterfall highlights
    for y in range(126, 200, 2):
        wid = 10 + (y - 126) // 6
        cx = 118 + int(4 * math.sin(y / 7.0))
        rect(cx - wid, y, cx + wid, y + 1, (88, 142, 190))
        if y % 6 == 0:
            rect(cx - wid + 4, y, cx + wid - 6, y + 1, (168, 212, 236))

    # castle on the right cliff
    stone, stone_d, stone_l = (44, 38, 72), (30, 26, 54), (66, 58, 100)
    roof, roof_l = (206, 78, 122), (240, 132, 162)
    win = (255, 209, 102)
    # cliff
    for x in range(176, 320):
        top = 118 + int(10 * math.sin(x / 23.0))
        rect(x, top, x + 1, 200, (24, 24, 52))
    # main keep
    rect(220, 74, 268, 128, stone)
    rect(220, 74, 224, 128, stone_l)
    rect(264, 74, 268, 128, stone_d)
    # battlements
    for x in range(220, 268, 6):
        rect(x, 69, x + 3, 74, stone)
    # towers
    for tx, tw, th, rh in [(204, 16, 74, 32), (268, 16, 86, 36), (238, 12, 60, 26)]:
        ty = 128 - th
        rect(tx, ty, tx + tw, 128, stone)
        rect(tx, ty, tx + 3, 128, stone_l)
        rect(tx + tw - 3, ty, tx + tw, 128, stone_d)
        # conical roof steps
        for i in range(rh):
            half = max(1, int((i + 1) * (tw / 2 + 2) / rh))
            rect(tx + tw // 2 - half, ty - rh + i, tx + tw // 2 + half, ty - rh + i + 1, roof if i % 3 else roof_l)
        # lit windows
        for wy in range(ty + 8, 122, 12):
            rect(tx + tw // 2 - 1, wy, tx + tw // 2 + 2, wy + 4, win)
    # keep windows
    for wx in (228, 240, 252, 260):
        for wy in (84, 98, 112):
            rect(wx, wy, wx + 3, wy + 5, win if (wx + wy) % 5 else (255, 236, 170))
    # gate
    rect(238, 112, 250, 128, (22, 16, 34))
    rect(241, 109, 247, 112, (22, 16, 34))

    # foreground pines left & right
    def pine(x, base, hgt, col=(10, 14, 30)):
        for i in range(hgt // 3):
            half = 1 + i
            rect(x - half, base - i * 3 - 3, x + half + 1, base - i * 3, col)

    for x, base, hgt in [(8, 192, 62), (22, 200, 74), (38, 190, 54), (58, 200, 66), (74, 184, 48),
                         (290, 196, 60), (304, 190, 54), (312, 200, 72), (170, 188, 40)]:
        pine(x, base, hgt)

    # water reflection of moon + windows
    for y in range(142, 196, 3):
        ww = max(2, 10 - (y - 142) // 5)
        rect(246 - ww // 2, y, 246 + ww // 2, y + 1, (255, 218, 170))

    # upscale crisp
    big = img.resize((W, H), Image.Resampling.NEAREST)
    # subtle CRT scanlines
    bd = ImageDraw.Draw(big, "RGBA")
    for y in range(0, H, 4):
        bd.line([(0, y), (W, y)], fill=(0, 0, 0, 26))
    big.save(path, optimize=True)


def palette_v2(base_name: str, c: dict) -> dict:
    """Build a Noctalia v2 palette JSON (dark + light variants). c: role->hex"""
    variant = {
        "source_color": c["primary"],
        "primary": c["primary"], "on_primary": c["on_primary"],
        "primary_container": c["primary_container"], "on_primary_container": c["on_primary_container"],
        "primary_fixed": c["primary_container"], "primary_fixed_dim": c["primary"],
        "on_primary_fixed": c["on_primary"], "on_primary_fixed_variant": c["on_primary_container"],
        "surface_tint": c["primary"],
        "secondary": c["secondary"], "on_secondary": c["on_secondary"],
        "secondary_container": c["secondary_container"], "on_secondary_container": c["on_secondary_container"],
        "tertiary": c["tertiary"], "on_tertiary": c["on_tertiary"],
        "tertiary_container": c["tertiary_container"], "on_tertiary_container": c["on_tertiary_container"],
        "error": c["error"], "on_error": c["on_error"],
        "error_container": c["error_container"], "on_error_container": c["on_error_container"],
        "surface": c["surface"], "on_surface": c["on_surface"],
        "surface_variant": c["surface_variant"], "on_surface_variant": c["on_surface_variant"],
        "surface_dim": c["surface_dim"], "surface_bright": c["surface_bright"],
        "surface_container_lowest": c["surface_container_lowest"],
        "surface_container_low": c["surface_container_low"],
        "surface_container": c["surface_container"],
        "surface_container_high": c["surface_container_high"],
        "surface_container_highest": c["surface_container_highest"],
        "outline": c["outline"], "outline_variant": c["outline_variant"],
        "shadow": "#000000", "scrim": "#000000",
        "hover": c["hover"], "on_hover": c["on_hover"],
        "inverse_surface": c["on_surface"], "inverse_on_surface": c["surface"],
        "inverse_primary": c["primary_container"],
        "background": c["background"], "on_background": c["on_background"],
        "terminal": {
            "background": c["term_bg"], "foreground": c["term_fg"],
            "cursor": c["term_cursor"], "cursor_text": c["term_cursor_text"],
            "selection_bg": c["term_sel_bg"], "selection_fg": c["term_sel_fg"],
            "normal": c["ansi_normal"],
            "bright": c["ansi_bright"],
        },
    }
    return {"version": 2, "base": base_name, "dark": variant, "light": variant}


def yazi_theme_toml(c: dict) -> str:
    return f'''# VMWM creativity - yazi square/flat theme ({c["name"]})
[flavor]
dark = ""
light = ""

[mgr]
cwd = {{ fg = "{c['cwd']}", bold = true }}
border_symbol = "│"
border_style = {{ fg = "{c['border']}" }}
find_keyword = {{ fg = "{c['accent']}", bold = true }}
find_position = {{ fg = "{c['hl_fg']}", bg = "{c['hl_bg']}", bold = true }}
symlink_target = {{ fg = "{c['dim']}" }}

[indicator]
parent = {{ fg = "{c['dim']}" }}
current = {{ fg = "{c['hl_fg']}", bg = "{c['hl_bg']}", bold = true }}
preview = {{}}
padding = {{ open = "", close = "" }}

[tabs]
active = {{ fg = "{c['hl_fg']}", bg = "{c['hl_bg']}", bold = true }}
inactive = {{ fg = "{c['dim']}", bg = "reset" }}
sep_inner = {{ open = "", close = "" }}
sep_outer = {{ open = "", close = "" }}

[mode]
normal_main = {{ fg = "{c['hl_fg']}", bg = "{c['hl_bg']}", bold = true }}
normal_alt = {{ fg = "{c['dim']}", bg = "reset" }}
select_main = {{ fg = "{c['sel_fg']}", bg = "{c['sel_bg']}", bold = true }}
select_alt = {{ fg = "{c['sel_bg']}", bg = "reset" }}
unset_main = {{ fg = "{c['warn_fg']}", bg = "{c['warn_bg']}", bold = true }}
unset_alt = {{ fg = "{c['warn_bg']}", bg = "reset" }}

[status]
overall = {{ fg = "{c['status']}", bg = "reset" }}
sep_left = {{ open = "", close = "" }}
sep_right = {{ open = "", close = "" }}
progress_label = {{ bold = true }}
progress_normal = {{ fg = "{c['cwd']}", bg = "{c['border']}" }}
progress_error = {{ fg = "{c['warn_fg']}", bg = "{c['border']}" }}
'''


def foot_ini(c: dict) -> str:
    n, b = c["ansi_normal"], c["ansi_bright"]
    return f'''[main]
font={c.get("font", "JetBrainsMono Nerd Font:size=14")}
pad=8x8
dpi-aware=no

[scrollback]
lines=2000

[colors-dark]
alpha={c["alpha"]}
background={c["term_bg"].lstrip("#")}
foreground={c["term_fg"].lstrip("#")}
regular0={n["black"].lstrip("#")}
regular1={n["red"].lstrip("#")}
regular2={n["green"].lstrip("#")}
regular3={n["yellow"].lstrip("#")}
regular4={n["blue"].lstrip("#")}
regular5={n["magenta"].lstrip("#")}
regular6={n["cyan"].lstrip("#")}
regular7={n["white"].lstrip("#")}
bright0={b["black"].lstrip("#")}
bright1={b["red"].lstrip("#")}
bright2={b["green"].lstrip("#")}
bright3={b["yellow"].lstrip("#")}
bright4={b["blue"].lstrip("#")}
bright5={b["magenta"].lstrip("#")}
bright6={b["cyan"].lstrip("#")}
bright7={b["white"].lstrip("#")}
'''


def starship_toml(c: dict) -> str:
    return c["starship"]


def noctalia_settings(c: dict) -> str:
    b = c["bar"]
    ui = c.get("ui", {})
    anim_on = c.get("anim", {}).get("enabled", True)
    anim_ms = 300.0 if anim_on else 0.0
    def arr(key, default):
        return ", ".join(f'"{x}"' for x in b.get(key, default))
    start_w = arr("start", ["launcher", "workspaces"])
    center_w = arr("center", ["clock"])
    end_w = arr("end", ["color_picker", "screenshot", "annotate", "themeswitch", "shortcuts", "network", "session"])
    dock_block = ""
    dock = ui.get("dock")
    if isinstance(dock, dict):
        pinned = ", ".join(f'"{x}"' for x in dock.get("pinned", []))
        dock_radius = dock.get("radius", 16)
        dock_block = f'''
[dock]
enabled = true
position = "{dock.get("position", "bottom")}"
auto_hide = false
launcher_position = "{dock.get("launcher_position", "start")}"
pinned = [ {pinned} ]
icon_size = {dock.get("icon_size", 44)}
background_opacity = {dock.get("background_opacity", 0.82)}
border = "{dock.get("border", "outline_variant")}"
border_width = {dock.get("border_width", 0.0)}
radius = {dock_radius}
radius_top_left = {dock.get("radius_top_left", dock_radius)}
radius_top_right = {dock.get("radius_top_right", dock_radius)}
radius_bottom_left = {dock.get("radius_bottom_left", dock_radius)}
radius_bottom_right = {dock.get("radius_bottom_right", dock_radius)}
margin_edge = {dock.get("margin_edge", 0)}
margin_ends = {dock.get("margin_ends", 0)}
main_axis_padding = {dock.get("main_axis_padding", 16)}
cross_axis_padding = {dock.get("cross_axis_padding", 8)}
item_spacing = {dock.get("item_spacing", 6)}
magnification = {str(dock.get("magnification", True)).lower()}
show_running = {str(dock.get("show_running", True)).lower()}
show_dots = {str(dock.get("show_dots", False)).lower()}
reserve_space = {str(dock.get("reserve_space", True)).lower()}
shadow = {str(dock.get("shadow", True)).lower()}
compositor_blur = {str(dock.get("compositor_blur", True)).lower()}
'''
    panel = ui.get("panel", {})
    panel_block = ""
    if panel:
        panel_block = f'''
[shell.panel]
transparency_mode = "{panel.get("transparency", "solid")}"
control_center_placement = "{panel.get("cc_placement", "floating")}"
control_center_position = "{panel.get("cc_position", "auto")}"
launcher_placement = "{panel.get("launcher_placement", "floating")}"
launcher_position = "{panel.get("launcher_position", "center")}"
shadow = {str(panel.get("shadow", True)).lower()}
borders = {str(panel.get("borders", True)).lower()}
border_color = "{panel.get("border_color", "primary")}"
border_width = {panel.get("border_width", 1.0)}
'''
    cc = ui.get("control_center", {})
    cc_hidden = ", ".join(f'"{x}"' for x in cc.get("hidden_tabs", []))
    cc_block = f'''width = {cc.get("width", 700)}
show_shortcut_labels = {str(cc.get("show_shortcut_labels", True)).lower()}
hidden_tabs = [ {cc_hidden} ]
'''
    dw_block = ""
    clocks = ui.get("clocks", {})
    if clocks:
        lines = ["[desktop_widgets]", "enabled = true", ""]
        for wid, w in clocks.items():
            lines += [
                f"[desktop_widgets.widget.{wid}]",
                'type = "clock"',
                'output = "Virtual-1"',
                f"cx = {w['cx']}",
                f"cy = {w['cy']}",
                f"box_width = {w['box_width']}",
                f"box_height = {w['box_height']}",
                "rotation = 0.0",
                "enabled = true",
                "",
                f"[desktop_widgets.widget.{wid}.settings]",
                f'format = "{w.get("format", "%H:%M")}"',
                'clock_style = "digital"',
                f'color = "{w.get("color", "#ffffff")}"',
                f"background = {str(w.get('background', False)).lower()}",
            ]
            if w.get("background"):
                lines += [
                    f'background_color = "{w.get("background_color", "#000000")}"',
                    f"background_opacity = {w.get('background_opacity', 0.7)}",
                    f"background_radius = {w.get('background_radius', 16.0)}",
                    f"background_padding = {w.get('background_padding', 10.0)}",
                ]
            lines += [
                f"shadow = {str(w.get('shadow', False)).lower()}",
                "show_seconds = false",
                "",
            ]
        dw_block = "\n".join(lines) + "\n"
    extra_bars = ui.get("extra_bars", {})
    extra_bar_block = ""
    if extra_bars:
        order = ["default", *extra_bars.keys()]
        order_s = ", ".join(f'"{x}"' for x in order)
        lines = ["[bar]", f"order = [ {order_s} ]", ""]
        for bname, eb in extra_bars.items():
            s2 = ", ".join(f'"{x}"' for x in eb.get("start", []))
            c2 = ", ".join(f'"{x}"' for x in eb.get("center", []))
            e2 = ", ".join(f'"{x}"' for x in eb.get("end", []))
            br = eb.get("radius", 18)
            lines += [
                f"[bar.{bname}]",
                "enabled = true",
                f'position = "{eb.get("position", "top")}"',
                f'thickness = {eb.get("thickness", 34)}',
                f'padding = {eb.get("padding", 12)}',
                f'widget_spacing = {eb.get("spacing", 8)}',
                f'margin_ends = {eb.get("margin_ends", 0)}',
                f'margin_edge = {eb.get("margin_edge", 12)}',
                f'margin_opposite_edge = {eb.get("margin_opposite_edge", 0)}',
                f'radius = {br}',
                f'radius_top_left = {eb.get("radius_top_left", br)}',
                f'radius_top_right = {eb.get("radius_top_right", br)}',
                f'radius_bottom_left = {eb.get("radius_bottom_left", br)}',
                f'radius_bottom_right = {eb.get("radius_bottom_right", br)}',
                f'capsule = {str(eb.get("capsule", False)).lower()}',
                f'background_opacity = {eb.get("opacity", 0.0)}',
                f'border = "{eb.get("border", "outline_variant")}"',
                f'border_width = {eb.get("border_width", 0.0)}',
                f'shadow = {str(eb.get("shadow", False)).lower()}',
                f'reserve_space = {str(eb.get("reserve_space", True)).lower()}',
                f'start = [ {s2} ]',
                f'center = [ {c2} ]',
                f'end = [ {e2} ]',
                "",
            ]
        extra_bar_block = "\n".join(lines) + "\n"
    return f'''# VMWM creativity - Noctalia settings ({c["name"]} theme)

[shell]
setup_wizard_enabled = false
telemetry_enabled = false
corner_radius_scale = 0.0

[shell.launcher]
layout = "{ui.get("launcher_layout", "full")}"
search_position = "{ui.get("launcher_search", "top")}"
{panel_block}
[control_center]
sidebar = "{ui.get("sidebar", "compact")}"
{cc_block}
[accessibility]
font_scale = 1.2

[theme]
source = "custom"
custom_palette = "{c["name"]}"
mode = "{c["mode"]}"

[wallpaper]
enabled = true
fill_mode = "stretch"
transition_duration = {anim_ms}
transition_on_startup = false

# Per-theme lock screen (passwordless grace window for the lab; any key unlocks)
[lockscreen]
enabled = true
transition = {c["lock"]["transition"]}
transition_duration = {c["lock"]["duration"]}
tint_color = "{c["lock"]["tint_color"]}"
tint_intensity = {c["lock"]["tint_intensity"]}
blur_intensity = {c["lock"]["blur_intensity"]}
blurred_desktop = false
wallpaper = ""
grace_period_seconds = 30

[lockscreen_widgets]
enabled = true
{c["lock"]["widgets"]}
[shell.screenshot]
save_to_file = true
copy_to_clipboard = true
directory = "~/Pictures/Screenshots"
format = "png"
annotate = true
freeze_screen = true

[widget.screenshot]
glyph = "screenshot"

[widget.annotate]
type = "custom_button"
glyph = "pencil"
tooltip = "Screen annotation (live) · Super+Shift+D"

[widget.annotate.actions]
left = "annotate"

# Palette icon only (no hover label/tooltip): click opens the theme menu.
[widget.themeswitch]
type = "custom_button"
glyph = "palette"

[widget.themeswitch.actions]
left = "exec vmwm-hypr-theme pick"
right = "exec vmwm-hypr-theme next"

[widget.shortcuts]
type = "custom_button"
glyph = "keyboard"
tooltip = """
Super+Alt+T    Theme menu (wmenu)
Super+Alt+N    Next theme
Super+Return   Terminal
Super+E        Files (yazi)
Super+F        Files (Thunar)
Super+B        Ladybird
Super+P        Launcher
Tap Super      Launcher (tap)
Super+C        Color picker
Print          Screenshot
Shift+Print    Fullscreen shot
Super+Shift+D  Annotate (live)
Super+Q        Close window
Super+Space    Float / maximize
Super+M        Fullscreen
Super+T        Toggle split
Super+Arrows   Focus window
Super+Shift+Arrows  Move window
Super+1..4     Workspaces 1–4
Super+Shift+1..4  Move to ws
Super+LMB/RMB  Move / resize
"""

[widget.shortcuts.actions]
left = "none"

[bar.default]
enabled = true
position = "{b.get("position", "top")}"
thickness = {b["thickness"]}
padding = {b["padding"]}
widget_spacing = {b["spacing"]}
margin_ends = {b["margin_ends"]}
margin_edge = {b["margin_edge"]}
margin_opposite_edge = {b.get("margin_opposite_edge", 0)}
radius = {b["radius"]}
radius_top_left = {b.get("radius_top_left", b["radius"])}
radius_top_right = {b.get("radius_top_right", b["radius"])}
radius_bottom_left = {b.get("radius_bottom_left", b["radius"])}
radius_bottom_right = {b.get("radius_bottom_right", b["radius"])}
concave_edge_corners = {str(b.get("concave_edge_corners", False)).lower()}
capsule = {str(b.get("capsule", False)).lower()}
capsule_border_width = {b.get("capsule_border_width", 1.0)}
capsule_fill = "{b.get("capsule_fill", "surface_container")}"
capsule_opacity = {b.get("capsule_opacity", 1.0)}
capsule_padding = {b.get("capsule_padding", 6.0)}
capsule_thickness = {b.get("capsule_thickness", 0.76)}
background_opacity = {b["opacity"]}
border = "{b["border"]}"
border_width = {b["border_width"]}
shadow = {str(b["shadow"]).lower()}
compositor_blur = {str(b.get("compositor_blur", True)).lower()}
contact_shadow = {str(b.get("contact_shadow", False)).lower()}
hover_highlight = {str(b.get("hover_highlight", True)).lower()}
reserve_space = {str(b.get("reserve_space", True)).lower()}
start = [ {start_w} ]
center = [ {center_w} ]
end = [ {end_w} ]
{dock_block}{dw_block}{extra_bar_block}'''



def gtk_settings_ini(name: str, mode: str, animate: bool = True) -> str:
    dark = mode != "light"
    return f"""# VMWM creativity - GTK3 settings ({name})
[Settings]
gtk-theme-name={'Adwaita-dark' if dark else 'Adwaita'}
gtk-application-prefer-dark-theme={1 if dark else 0}
gtk-icon-theme-name=Adwaita
gtk-font-name=JetBrainsMono Nerd Font 10
gtk-enable-animations={'true' if animate else 'false'}
"""


def gtk_css(name: str, pal: dict) -> str:
    p = pal
    return f"""/* VMWM creativity - GTK3 theme ({name}) */
@import url("vmwm-radius.css");

@define-color theme_selected_bg_color {p['primary']};
@define-color theme_selected_fg_color {p['on_primary']};
@define-color accent_color {p['primary']};
@define-color accent_bg_color {p['primary']};
@define-color accent_fg_color {p['on_primary']};

window, window.background, dialog {{ background-color: {p['surface']}; color: {p['on_surface']}; }}
.titlebar, headerbar, toolbar, menubar {{ background-color: {p['surface_container']}; background-image: none; color: {p['on_surface']}; border-color: {p['outline_variant']}; box-shadow: none; }}
menubar > menuitem:hover, menu menuitem:hover {{ background-color: {p['primary']}; color: {p['on_primary']}; }}
menu, popover, .popover, tooltip {{ background-color: {p['surface_container']}; color: {p['on_surface']}; border-color: {p['outline_variant']}; }}
button {{ background-color: {p['surface_container_high']}; background-image: none; color: {p['on_surface']}; border-color: {p['outline_variant']}; box-shadow: none; text-shadow: none; -gtk-icon-shadow: none; }}
button:hover {{ background-color: {p['hover']}; color: {p['on_hover']}; }}
button:active, button:checked {{ background-color: {p['primary']}; color: {p['on_primary']}; }}
entry {{ background-color: {p['surface_container_low']}; color: {p['on_surface']}; border-color: {p['outline_variant']}; box-shadow: none; }}
treeview.view, iconview, .view {{ background-color: {p['surface_container_lowest']}; color: {p['on_surface']}; }}
placessidebar, placessidebar list, .sidebar, .sidebar list {{ background-color: {p['surface_container_low']}; color: {p['on_surface']}; }}
placessidebar row:selected, placessidebar row:selected:focus, treeview.view:selected, iconview:selected, .view:selected {{ background-color: {p['primary']}; color: {p['on_primary']}; }}
scrollbar slider {{ background-color: {p['outline']}; border-color: transparent; }}
"""


def hyprland_lua(c: dict) -> str:
    h = c["hypr"]
    a = c["anim"]
    active_colors = ", ".join(f'"{x}"' for x in h["active"])
    angle = f', angle = {h["angle"]}' if len(h["active"]) > 1 else ""
    blur = "true" if h["blur"] else "false"
    shadow = "true" if h["shadow"] else "false"
    anim_on = a.get("enabled", True)
    anim_str = "true" if anim_on else "false"
    if anim_on:
        cpx0, cpy0, cpx1, cpy1 = a["curve"]
        popin = a.get("popin", "")
        style_suffix = f', style = "{popin}"' if popin else ""
        anim_block = f'''hl.curve("smooth", {{ type = "bezier", points = {{ {{ {cpx0}, {cpy0} }}, {{ {cpx1}, {cpy1} }} }} }})

hl.animation({{ leaf = "global",      enabled = true, speed = {a["speed"]}, bezier = "default" }})
hl.animation({{ leaf = "windows",     enabled = true, speed = {a["speed"]}, bezier = "smooth" }})
hl.animation({{ leaf = "windowsIn",   enabled = true, speed = {a["speed"]}, bezier = "smooth"{style_suffix} }})
hl.animation({{ leaf = "windowsOut",  enabled = true, speed = {a["speed"]}, bezier = "smooth"{style_suffix} }})
hl.animation({{ leaf = "windowsMove", enabled = true, speed = {a["speed"]}, bezier = "smooth" }})
hl.animation({{ leaf = "border",      enabled = true, speed = {a["speed"]}, bezier = "smooth" }})
hl.animation({{ leaf = "fade",        enabled = true, speed = {a["speed"]}, bezier = "smooth" }})
hl.animation({{ leaf = "layers",      enabled = true, speed = {a["speed"]}, bezier = "smooth" }})
hl.animation({{ leaf = "workspaces",  enabled = true, speed = {a["ws_speed"]}, bezier = "smooth", style = "{a["ws"]}" }})
'''
    else:
        anim_block = "-- Animations are disabled for this static theme.\n"
    return f'''-- VMWM creativity - Hyprland "{c["name"]}" theme (switch with: vmwm-hypr-theme {c["name"]})
hl.config({{ autogenerated = false }})

local home         = os.getenv("HOME") or "/home/lab"
local terminal     = "foot"
local file_manager = "foot --app-id=vmwm-yazi -e yazi " .. home .. "/lab-demo"
local browser      = "ladybird"
local launcher     = "noctalia msg panel-toggle launcher"
local themeswitch  = "vmwm-hypr-theme pick"

hl.monitor({{ output = "", mode = "preferred", position = "auto", scale = 1 }})

hl.config({{
    input = {{
        kb_layout = "fr",
        kb_variant = "azerty",
        numlock_by_default = true,
        follow_mouse = 1,
        sensitivity = 0,
        touchpad = {{ natural_scroll = false }},
    }},
    general = {{
        gaps_in = {h["gaps_in"]},
        gaps_out = {h["gaps_out"]},
        border_size = {h["border"]},
        col = {{
            active_border   = {{ colors = {{ {active_colors} }}{angle} }},
            inactive_border = "{h["inactive"]}",
        }},
        layout = "dwindle",
        allow_tearing = false,
    }},
    decoration = {{
        rounding = 8, -- default; the theme menu / vmwm-radius overrides it live
        active_opacity = {h["active_opacity"]},
        inactive_opacity = {h["inactive_opacity"]},
        blur   = {{ enabled = {blur}, size = {h["blur_size"]}, passes = {h["blur_passes"]} }},
        shadow = {{ enabled = {shadow}, range = {h["shadow_range"]}, render_power = 3, color = {h["shadow_color"]} }},
        -- built-in Hyprland 0.57 wobbly spring deformation on move/resize
        wobble = {{ enabled = {anim_str}, mesh = 14, stiffness = 260, damping = 16, mass = 1.0, intensity = 0.30 }},
    }},
    animations = {{ enabled = {anim_str} }},
    dwindle = {{ preserve_split = true }},
    master  = {{ new_status = "master" }},
    misc = {{
        force_default_wallpaper = 0,
        disable_hyprland_logo = true,
    }},
}})

{anim_block}
hl.gesture({{ fingers = 3, direction = "horizontal", action = "workspace" }})
hl.gesture({{ fingers = 3, direction = "vertical",   action = "workspace" }})

hl.permission("/usr/(bin|local/bin)/grim", "screencopy", "allow")
hl.permission("/usr/(bin|local/bin)/noctalia", "screencopy", "allow")

hl.on("hyprland.start", function()
    -- Lab VM: starts Noctalia (no demo apps auto-started). On a real desktop (no
    -- vmwm-autostart) simply starts Noctalia.
    hl.exec_cmd("sh -c 'A=$HOME/.local/bin/vmwm-autostart; [ -x $A ] || A=/usr/local/bin/vmwm-autostart; if [ -x $A ]; then exec $A hyprland; else exec noctalia; fi'")
end)

local function bind(keys, disp, desc)
    hl.bind(keys, disp, {{ description = desc }})
end

bind("SUPER + RETURN", hl.dsp.exec_cmd(terminal),     "Terminal")
bind("SUPER + E",      hl.dsp.exec_cmd(file_manager), "File manager (yazi)")
bind("SUPER + F", hl.dsp.exec_cmd("thunar"), "File manager (Thunar)")
bind("SUPER + B",      hl.dsp.exec_cmd(browser),      "Browser (Ladybird)")
bind("SUPER + P",      hl.dsp.exec_cmd(launcher),     "Launcher")
bind("SUPER + C",      hl.dsp.exec_cmd("noctalia msg color-pick"), "Color picker")
bind("SUPER + ALT + T", hl.dsp.exec_cmd(themeswitch), "Hyprland theme menu")
bind("SUPER + ALT + N", hl.dsp.exec_cmd("vmwm-hypr-theme next"), "Next Hyprland colour theme")

-- Tap Super alone (release without pressing another key) opens the Noctalia launcher
hl.bind("SUPER + SUPER_L", hl.dsp.exec_cmd(launcher), {{ release = true, description = "Launcher (tap Super)" }})

bind("PRINT",            hl.dsp.exec_cmd("noctalia msg screenshot-region"),     "Region screenshot → annotate")
bind("SHIFT + PRINT",    hl.dsp.exec_cmd("noctalia msg screenshot-fullscreen"), "Fullscreen screenshot → annotate")
bind("SUPER + SHIFT + D", hl.dsp.exec_cmd("noctalia msg annotate"),            "Screen annotation (live)")

bind("SUPER + Q",     hl.dsp.window.close(), "Close window")
bind("SUPER + SPACE", hl.dsp.window.float({{ action = "toggle" }}), "Toggle floating")
bind("SUPER + M",     hl.dsp.window.fullscreen({{ mode = "fullscreen", action = "toggle" }}), "Fullscreen")

for _, d in ipairs({{ "left", "right", "up", "down" }}) do
    bind("SUPER + " .. d:upper(),         hl.dsp.focus({{ direction = d }}),       "Focus " .. d)
    bind("SUPER + SHIFT + " .. d:upper(), hl.dsp.window.move({{ direction = d }}), "Move window " .. d)
end

-- Workspaces: digits + AZERTY symbols (& é " ')
local ws_binds = {{
    {{ 1, "1", "ampersand" }},
    {{ 2, "2", "eacute" }},
    {{ 3, "3", "quotedbl" }},
    {{ 4, "4", "apostrophe" }},
}}
for _, w in ipairs(ws_binds) do
    for j = 2, #w do
        local k = w[j]
        bind("SUPER + " .. k,         hl.dsp.focus({{ workspace = w[1] }}),       "Workspace " .. w[1])
        bind("SUPER + SHIFT + " .. k, hl.dsp.window.move({{ workspace = w[1] }}), "Move window to workspace " .. w[1])
    end
end

bind("SUPER + T", hl.dsp.layout("togglesplit"), "Toggle split")

hl.bind("SUPER + mouse:272", hl.dsp.window.drag(),   {{ mouse = true }})
hl.bind("SUPER + mouse:273", hl.dsp.window.resize(), {{ mouse = true }})

'''


# --------------------------------------------------------------------------- #
# theme definitions
# --------------------------------------------------------------------------- #
def ansi(normal, bright):
    keys = ["black", "red", "green", "yellow", "blue", "magenta", "cyan", "white"]
    return dict(zip(keys, normal)), dict(zip(keys, bright))


N_HACK, B_HACK = ansi(
    ["#06140b", "#ff5f6d", "#00d95f", "#d7ff5f", "#3dd6c6", "#57e389", "#00ffc8", "#b8ffd0"],
    ["#1f5c36", "#ff8a93", "#55ff99", "#e9ff8a", "#7ff0e4", "#8ff5ae", "#7dffe0", "#eafff1"])
N_BW, B_BW = ansi(
    ["#141414", "#cfcfcf", "#bdbdbd", "#dedede", "#a8a8a8", "#c4c4c4", "#d6d6d6", "#ececec"],
    ["#5a5a5a", "#ffffff", "#e6e6e6", "#f2f2f2", "#cccccc", "#e0e0e0", "#f0f0f0", "#ffffff"])
N_SIMPLE, B_SIMPLE = ansi(
    ["#2b3440", "#c0566a", "#4f8a6b", "#a97a2f", "#4f7ca8", "#8265a8", "#3f8f9a", "#cfd8e0"],
    ["#7b8794", "#d97a8c", "#6fae8e", "#c99a4f", "#6f9cc8", "#a184c8", "#5fb3bd", "#ffffff"])
N_OLD, B_OLD = ansi(
    ["#241b3f", "#ff6e8a", "#b8e986", "#ffc857", "#7aa2f7", "#ff8fb3", "#7fe3e0", "#f3e4c8"],
    ["#4a3a75", "#ff9db1", "#d6f5a8", "#ffe08a", "#a3c0ff", "#ffb7cf", "#a8f2ef", "#fff6e3"])
N_PLAY, B_PLAY = ansi(
    ["#6b5563", "#f27d9b", "#7bbf8a", "#e0a83c", "#6fa8d6", "#c88ad6", "#6cc5c9", "#efe2d8"],
    ["#9c8492", "#ff9fb8", "#9ad6a8", "#f5c76a", "#8fc2ea", "#dca9e8", "#8fe0e3", "#ffffff"])
N_AURORA, B_AURORA = ansi(
    ["#071018", "#ff7b8a", "#8be9c7", "#ffe08a", "#7aa7ff", "#d3a6ff", "#6fe3d1", "#d6e8f2"],
    ["#355568", "#ffa1ab", "#b8ffea", "#fff0b8", "#a8c4ff", "#e3c4ff", "#a6fff2", "#ffffff"])
N_SAKURA, B_SAKURA = ansi(
    ["#3a2a30", "#c85a7c", "#6f9a8d", "#b58a3a", "#7a8fb8", "#b37aa8", "#5f9aa8", "#f3e4e8"],
    ["#7a646c", "#e17a9a", "#8fb8ab", "#d4aa5c", "#9bafd4", "#cf9bc4", "#7eb9c6", "#ffffff"])
N_SOL, B_SOL = ansi(
    ["#1a1410", "#ff8a80", "#a8c686", "#f0c36a", "#8fabd8", "#d98c7a", "#8fc7c0", "#e6d6c6"],
    ["#4a3a30", "#ffaea6", "#c9e3aa", "#ffdc99", "#abc4e8", "#f0b0a1", "#b3e3dd", "#fff6ea"])
N_ATELIER, B_ATELIER = ansi(
    ["#1e1c18", "#e2522e", "#5a8a5a", "#e3b23c", "#1f4fd1", "#8b5fbf", "#2f8f9d", "#dfd5c5"],
    ["#5c564c", "#ff7a55", "#7eae7e", "#ffd166", "#5c82e8", "#ad86db", "#56b5c4", "#fffaf0"])
N_ISLAND, B_ISLAND = ansi(
    ["#100a1f", "#ff7b9c", "#8be9c7", "#ffe08a", "#8a9bff", "#d3a6ff", "#6fe3d1", "#e8def8"],
    ["#3a2a5c", "#ffa1b8", "#b8ffea", "#fff0b8", "#aeb9ff", "#e3c4ff", "#a6fff2", "#ffffff"])
N_LAGOON, B_LAGOON = ansi(
    ["#1f2a37", "#d15b7c", "#4f8f7a", "#b78a3a", "#3b82c4", "#9b7fc4", "#3f9aa8", "#e6f1fa"],
    ["#5f6f80", "#e77b98", "#6fae99", "#d4aa5c", "#5fa0dc", "#b79ada", "#5fb7c4", "#ffffff"])
N_PAPER, B_PAPER = ansi(
    ["#2b2620", "#b5532f", "#6b7a4f", "#b88a3a", "#5a6f8f", "#9a6b7a", "#5f8f8a", "#e8e0d2"],
    ["#6b6256", "#d9774f", "#8c9b6d", "#d4aa5c", "#7a90b0", "#b98a99", "#82b3ad", "#fffaf0"])
N_FOLIO, B_FOLIO = ansi(
    ["#2b2823", "#b4677c", "#6f7f6a", "#b0904a", "#6a7f9a", "#9a7a9e", "#5f8f8a", "#e9e3d8"],
    ["#6b6258", "#d88a9d", "#91a38b", "#cdae6c", "#8ea4be", "#b99cbd", "#82b3ad", "#fffaf0"])
N_AUBERGINE, B_AUBERGINE = ansi(
    ["#2c001e", "#e95420", "#7ec796", "#f0c674", "#8c7ae6", "#b563b0", "#5fb3c4", "#f2e6ee"],
    ["#5e2750", "#ff8052", "#a7e4ba", "#ffe09a", "#b3a4f5", "#d58ed0", "#8ad5e2", "#ffffff"])
N_LUNA, B_LUNA = ansi(
    ["#0a1b49", "#d0342c", "#3c9a3c", "#e8a33d", "#245edb", "#8b5fbf", "#1f8fa8", "#e8eefc"],
    ["#3a62c0", "#ff6b6b", "#6fd06f", "#ffd166", "#5c8cff", "#b48ae6", "#5fc3d9", "#ffffff"])
N_MICA, B_MICA = ansi(
    ["#161616", "#e81123", "#16c60c", "#f2c811", "#0078d4", "#b45ef5", "#50e6ff", "#f3f3f3"],
    ["#555555", "#ff6b6b", "#6be36b", "#ffe066", "#4da3ff", "#d09bff", "#8bf2ff", "#ffffff"])
N_AQUA, B_AQUA = ansi(
    ["#1d1d1f", "#ff3b30", "#28cd41", "#ffcc00", "#007aff", "#af52de", "#32ade6", "#f5f5f7"],
    ["#6e6e73", "#ff6961", "#5ee274", "#ffe066", "#4da3ff", "#c88cf0", "#70c9f5", "#ffffff"])
UTIL_WIDGETS = ["color_picker", "screenshot", "annotate",
                "themeswitch", "shortcuts", "network", "session"]


def starship_for(user, host, directory, branch, ok, err, glyph="❯"):
    return f'''add_newline = true
format = "$username$hostname$directory$git_branch$character"

[username]
show_always = true
style_user = "bold {user}"
style_root = "bold {err}"
format = "[$user]($style)"

[hostname]
ssh_only = false
style = "bold {host}"
format = "[@$hostname]($style) "

[directory]
style = "bold {directory}"
truncation_length = 3
format = "in [$path](bold {directory}) "

[git_branch]
style = "bold {branch}"
format = "[$branch]($style) "

[character]
success_symbol = "[{glyph}](bold {ok})"
error_symbol = "[{glyph}](bold {err})"
'''


THEME_DEFS = {
    "hacker": dict(
        name="hacker", mode="dark", title="hacker", palette_base="VMWM Hacker",
        hypr=dict(gaps_in=6, gaps_out=10, border=2, active=["rgb(00ff66)"], angle=45,
                  inactive="rgba(00ff6633)", rounding=0, active_opacity=1.0, inactive_opacity=0.96,
                  blur=False, blur_size=3, blur_passes=1, shadow=False, shadow_range=8,
                  shadow_color="0x88000000", bezier=0.9, speed=5),
        bar=dict(thickness=28, padding=14, spacing=8, margin_ends=0, margin_edge=0, radius=0,
                 opacity=0.92, border="#00ff66", border_width=1.0, shadow=False),
        foot=dict(alpha=0.88, term_bg="#020604", term_fg="#b8ffd0", term_cursor="#00ff66",
                  term_cursor_text="#020604", term_sel_bg="#0f5a2c", term_sel_fg="#eafff1",
                  ansi_normal=N_HACK, ansi_bright=B_HACK),
        yazi=dict(hl_fg="#020604", hl_bg="#00ff66", cwd="#00ff66", border="#0f5a2c",
                  accent="#00ff66", dim="#4f9f6e", status="#7ddc9c",
                  sel_fg="#020604", sel_bg="#00ffc8", warn_fg="#020604", warn_bg="#ff5f6d"),
        palette=dict(
            primary="#00ff66", on_primary="#02140a",
            primary_container="#0f4a26", on_primary_container="#c8ffd9",
            secondary="#7ddc9c", on_secondary="#06210f",
            secondary_container="#12402a", on_secondary_container="#d5ffe3",
            tertiary="#00ffc8", on_tertiary="#00241b",
            tertiary_container="#0d4a40", on_tertiary_container="#c8fff2",
            error="#ff5f6d", on_error="#2a0507", error_container="#5a1017", on_error_container="#ffd6d9",
            surface="#05100a", on_surface="#c8ffd9", surface_variant="#0f2a1a", on_surface_variant="#7ed69a",
            surface_dim="#020604", surface_bright="#123a22",
            surface_container_lowest="#010302", surface_container_low="#040d08",
            surface_container="#07170e", surface_container_high="#0a2015", surface_container_highest="#0e2c1c",
            outline="#1f6b3c", outline_variant="#0f3a22",
            hover="#0f3a22", on_hover="#c8ffd9", background="#020604", on_background="#c8ffd9"),
        starship='''add_newline = true
format = "$username$hostname$directory$git_branch$character"

[username]
show_always = true
style_user = "bold #00ff66"
style_root = "bold #ff5f6d"
format = "[$user]($style)"

[hostname]
ssh_only = false
style = "bold #00b34a"
format = "[@$hostname]($style) "

[directory]
style = "bold #00ff66"
truncation_length = 3
format = "[$path](bold #00ff66) "

[git_branch]
style = "bold #00ffc8"
format = "[$branch]($style) "

[character]
success_symbol = "[➜](bold #00ff66)"
error_symbol = "[➜](bold #ff5f6d)"
''',
    ),
    "bw": dict(
        name="bw", mode="dark", title="b&w", palette_base="VMWM Black & White",
        hypr=dict(gaps_in=8, gaps_out=12, border=3, active=["rgb(ffffff)"], angle=45,
                  inactive="rgba(88888866)", rounding=0, active_opacity=1.0, inactive_opacity=0.96,
                  blur=False, blur_size=3, blur_passes=1, shadow=False, shadow_range=8,
                  shadow_color="0x88000000", bezier=0.9, speed=4),
        bar=dict(thickness=30, padding=14, spacing=8, margin_ends=0, margin_edge=0, radius=0,
                 opacity=1.0, border="#ffffff", border_width=1.0, shadow=False),
        foot=dict(alpha=0.90, term_bg="#0a0a0a", term_fg="#f2f2f2", term_cursor="#ffffff",
                  term_cursor_text="#0a0a0a", term_sel_bg="#3a3a3a", term_sel_fg="#ffffff",
                  ansi_normal=N_BW, ansi_bright=B_BW),
        yazi=dict(hl_fg="#050505", hl_bg="#ffffff", cwd="#ffffff", border="#555555",
                  accent="#ffffff", dim="#8a8a8a", status="#bdbdbd",
                  sel_fg="#050505", sel_bg="#d0d0d0", warn_fg="#050505", warn_bg="#a8a8a8"),
        palette=dict(
            primary="#ffffff", on_primary="#050505",
            primary_container="#3a3a3a", on_primary_container="#ffffff",
            secondary="#c8c8c8", on_secondary="#111111",
            secondary_container="#2e2e2e", on_secondary_container="#f0f0f0",
            tertiary="#9a9a9a", on_tertiary="#0a0a0a",
            tertiary_container="#262626", on_tertiary_container="#ededed",
            error="#e0e0e0", on_error="#111111", error_container="#3a3a3a", on_error_container="#ffffff",
            surface="#0c0c0c", on_surface="#f2f2f2", surface_variant="#242424", on_surface_variant="#c8c8c8",
            surface_dim="#050505", surface_bright="#2a2a2a",
            surface_container_lowest="#050505", surface_container_low="#0a0a0a",
            surface_container="#141414", surface_container_high="#1c1c1c", surface_container_highest="#242424",
            outline="#6a6a6a", outline_variant="#3a3a3a",
            hover="#2e2e2e", on_hover="#ffffff", background="#050505", on_background="#f2f2f2"),
        starship='''add_newline = true
format = "$directory$git_branch$character"

[directory]
style = "bold #ffffff"
truncation_length = 3
format = "[$path](bold #ffffff) "

[git_branch]
style = "bold #a8a8a8"
format = "[$branch]($style) "

[character]
success_symbol = "[❯](bold #ffffff)"
error_symbol = "[❯](bold #8a8a8a)"
''',
    ),
    "simple": dict(
        name="simple", mode="light", title="simple", palette_base="VMWM Simple",
        hypr=dict(gaps_in=10, gaps_out=16, border=2, active=["rgb(4f7ca8)"], angle=45,
                  inactive="rgba(aab7c4aa)", rounding=4, active_opacity=1.0, inactive_opacity=1.0,
                  blur=True, blur_size=4, blur_passes=1, shadow=True, shadow_range=10,
                  shadow_color="0x22000000", bezier=0.9, speed=4),
        bar=dict(thickness=30, padding=16, spacing=10, margin_ends=0, margin_edge=0, radius=4,
                 opacity=0.96, border="#cfd7df", border_width=0.0, shadow=False),
        foot=dict(alpha=0.92, term_bg="#fbfcfd", term_fg="#2b3440", term_cursor="#4f7ca8",
                  term_cursor_text="#fbfcfd", term_sel_bg="#cfe0f0", term_sel_fg="#1c2833",
                  ansi_normal=N_SIMPLE, ansi_bright=B_SIMPLE),
        yazi=dict(hl_fg="#ffffff", hl_bg="#4f7ca8", cwd="#446a8a", border="#cfd7df",
                  accent="#4f7ca8", dim="#8795a3", status="#4a5866",
                  sel_fg="#ffffff", sel_bg="#7a9b8e", warn_fg="#ffffff", warn_bg="#c0566a"),
        palette=dict(
            primary="#4f7ca8", on_primary="#ffffff",
            primary_container="#d8e7f5", on_primary_container="#17324a",
            secondary="#6f8fa8", on_secondary="#ffffff",
            secondary_container="#dde8f0", on_secondary_container="#1f3346",
            tertiary="#7a9b8e", on_tertiary="#ffffff",
            tertiary_container="#dcebe4", on_tertiary_container="#1e3a31",
            error="#c0566a", on_error="#ffffff", error_container="#f6d7dd", on_error_container="#4a1620",
            surface="#fbfcfd", on_surface="#26313c", surface_variant="#e7ebef", on_surface_variant="#566370",
            surface_dim="#eef1f4", surface_bright="#ffffff",
            surface_container_lowest="#ffffff", surface_container_low="#f6f8fa",
            surface_container="#eef1f4", surface_container_high="#e7ebef", surface_container_highest="#dfe5ea",
            outline="#8795a3", outline_variant="#cfd7df",
            hover="#e3ebf2", on_hover="#1f2b36", background="#f7f9fb", on_background="#26313c"),
        starship='''add_newline = true
format = "$directory$git_branch$character"

[directory]
style = "bold #3b5f80"
truncation_length = 3
format = "[$path](bold #3b5f80) "

[git_branch]
style = "bold #7a9b8e"
format = "[$branch]($style) "

[character]
success_symbol = "[❯](bold #4f7ca8)"
error_symbol = "[❯](bold #c0566a)"
''',
    ),
    "old-era": dict(
        name="old-era", mode="dark", title="old era", palette_base="VMWM Old Era",
        hypr=dict(gaps_in=6, gaps_out=10, border=3, active=["rgb(ffb347)", "rgb(ff5e8a)"], angle=45,
                  inactive="rgba(4a3a75cc)", rounding=0, active_opacity=1.0, inactive_opacity=0.96,
                  blur=False, blur_size=3, blur_passes=1, shadow=True, shadow_range=10,
                  shadow_color="0x66000000", bezier=0.95, speed=4),
        bar=dict(thickness=34, padding=16, spacing=10, margin_ends=0, margin_edge=0, radius=0,
                 opacity=0.96, border="#ffb347", border_width=2.0, shadow=True),
        foot=dict(alpha=0.85, term_bg="#17122b", term_fg="#ffe8bd", term_cursor="#ffb347",
                  term_cursor_text="#17122b", term_sel_bg="#4a3a75", term_sel_fg="#fff3da",
                  ansi_normal=N_OLD, ansi_bright=B_OLD),
        yazi=dict(hl_fg="#17122b", hl_bg="#ffb347", cwd="#ffd166", border="#4a3a75",
                  accent="#ffb347", dim="#9a88c8", status="#c9b8ff",
                  sel_fg="#17122b", sel_bg="#ff8fb3", warn_fg="#17122b", warn_bg="#ff6e8a"),
        palette=dict(
            primary="#ffb347", on_primary="#2a1a05",
            primary_container="#5a3d1e", on_primary_container="#ffe8bd",
            secondary="#ff8fb3", on_secondary="#3a1020",
            secondary_container="#5c2a44", on_secondary_container="#ffd6e4",
            tertiary="#7fe3e0", on_tertiary="#04262a",
            tertiary_container="#1d4c52", on_tertiary_container="#c8fbf8",
            error="#ff6e8a", on_error="#2a0510", error_container="#5a1a2c", on_error_container="#ffd6df",
            surface="#1f1838", on_surface="#ffe8bd", surface_variant="#3a2f63", on_surface_variant="#c9b8ff",
            surface_dim="#120e22", surface_bright="#372a5a",
            surface_container_lowest="#0e0a1c", surface_container_low="#17122b",
            surface_container="#1f1838", surface_container_high="#261e44", surface_container_highest="#2f2552",
            outline="#7a68a8", outline_variant="#4a3a75",
            hover="#3d2f6b", on_hover="#ffe8bd", background="#120e22", on_background="#ffe8bd"),
        starship='''add_newline = true
format = "$username$hostname$directory$git_branch$character"

[username]
show_always = true
style_user = "bold #ffb347"
style_root = "bold #ff6e8a"
format = "[$user]($style)"

[hostname]
ssh_only = false
style = "bold #ff8fb3"
format = "[@$hostname]($style) "

[directory]
style = "bold #ffd166"
truncation_length = 3
format = "in [$path](bold #ffd166) "

[git_branch]
style = "bold #7fe3e0"
format = "[$branch]($style) "

[character]
success_symbol = "[╰─❯](bold #ffb347)"
error_symbol = "[╰─❯](bold #ff6e8a)"
''',
    ),
    "aurora": dict(
        name="aurora", mode="dark", title="aurora", palette_base="VMWM Aurora",
        hypr=dict(gaps_in=12, gaps_out=18, border=2, active=["rgb(8be9c7)", "rgb(7aa7ff)"], angle=45,
                  inactive="rgba(5f8fa488)", rounding=14, active_opacity=1.0, inactive_opacity=0.92,
                  blur=True, blur_size=4, blur_passes=2, shadow=True, shadow_range=18,
                  shadow_color="0x66000000", bezier=0.9, speed=4),
        bar=dict(position="bottom", thickness=42, padding=16, spacing=12,
                 margin_ends=220, margin_edge=14, radius=21,
                 opacity=0.56, border="#8be9c7", border_width=1.0, shadow=True, capsule=True,
                 capsule_fill="surface_container", capsule_opacity=0.62, capsule_padding=8.0,
                 capsule_thickness=0.82, compositor_blur=True, contact_shadow=True,
                 start=["launcher", "workspaces"], center=["clock"],
                 end=UTIL_WIDGETS + ["control-center"]),
        foot=dict(alpha=0.84, term_bg="#07111a", term_fg="#e6f5ff", term_cursor="#8be9c7",
                  term_cursor_text="#07111a", term_sel_bg="#1c5b54", term_sel_fg="#ecfff8",
                  ansi_normal=N_AURORA, ansi_bright=B_AURORA),
        yazi=dict(hl_fg="#03221c", hl_bg="#8be9c7", cwd="#8be9c7", border="#1c5b54",
                  accent="#7aa7ff", dim="#6f8aa0", status="#b5cbdc",
                  sel_fg="#03221c", sel_bg="#7aa7ff", warn_fg="#2a0810", warn_bg="#ff7b8a"),
        palette=dict(
            primary="#8be9c7", on_primary="#03221c",
            primary_container="#1c5b54", on_primary_container="#d6fff2",
            secondary="#7aa7ff", on_secondary="#0a1433",
            secondary_container="#273a6b", on_secondary_container="#dbe5ff",
            tertiary="#d3a6ff", on_tertiary="#2a1045",
            tertiary_container="#4a2c6b", on_tertiary_container="#f0dcff",
            error="#ff7b8a", on_error="#3a0810", error_container="#5a1a28", on_error_container="#ffd7dc",
            surface="#07111a", on_surface="#e6f5ff", surface_variant="#1a2c3a", on_surface_variant="#b5cbdc",
            surface_dim="#040b11", surface_bright="#122636",
            surface_container_lowest="#03080d", surface_container_low="#0a1620",
            surface_container="#0e1d2a", surface_container_high="#132636", surface_container_highest="#1a3044",
            outline="#6f8aa0", outline_variant="#2d4254",
            hover="#1c3548", on_hover="#e6f5ff", background="#040b11", on_background="#e6f5ff"),
        starship=starship_for("#8be9c7", "#7aa7ff", "#d6fff2", "#d3a6ff", "#8be9c7", "#ff7b8a", "❯"),
    ),
    "sakura": dict(
        name="sakura", mode="light", title="sakura", palette_base="VMWM Sakura",
        hypr=dict(gaps_in=10, gaps_out=16, border=2, active=["rgb(c85a7c)"], angle=45,
                  inactive="rgba(c8a0aa88)", rounding=18, active_opacity=1.0, inactive_opacity=0.96,
                  blur=True, blur_size=4, blur_passes=1, shadow=True, shadow_range=14,
                  shadow_color="0x26000000", bezier=0.9, speed=4),
        bar=dict(position="left", thickness=52, padding=12, spacing=10,
                 margin_ends=170, margin_edge=16, radius=26,
                 opacity=0.78, border="#ffffff", border_width=1.0, shadow=True, capsule=True,
                 capsule_fill="surface_container", capsule_opacity=0.72, capsule_padding=7.0,
                 capsule_thickness=0.84, compositor_blur=True, contact_shadow=True,
                 start=["launcher", "workspaces"], center=["clock"],
                 end=UTIL_WIDGETS + ["control-center"]),
        foot=dict(alpha=0.92, term_bg="#fff7f8", term_fg="#2c1f23", term_cursor="#c85a7c",
                  term_cursor_text="#fff7f8", term_sel_bg="#ffd6e4", term_sel_fg="#401526",
                  ansi_normal=N_SAKURA, ansi_bright=B_SAKURA),
        yazi=dict(hl_fg="#fff7f8", hl_bg="#c85a7c", cwd="#c85a7c", border="#e7cdd5",
                  accent="#7a8fb8", dim="#a88a93", status="#5d494f",
                  sel_fg="#fff7f8", sel_bg="#7a8fb8", warn_fg="#ffffff", warn_bg="#ba1a1a"),
        palette=dict(
            primary="#c85a7c", on_primary="#fff7fa",
            primary_container="#ffd6e4", on_primary_container="#5a1730",
            secondary="#7a8fb8", on_secondary="#f7f9ff",
            secondary_container="#dfe7f7", on_secondary_container="#263450",
            tertiary="#6f9a8d", on_tertiary="#f6fffb",
            tertiary_container="#d5eee6", on_tertiary_container="#1b3d35",
            error="#ba1a1a", on_error="#ffffff", error_container="#ffdad6", on_error_container="#410002",
            surface="#fff7f8", on_surface="#2c1f23", surface_variant="#f3e3e7", on_surface_variant="#5d494f",
            surface_dim="#f5e7ea", surface_bright="#ffffff",
            surface_container_lowest="#ffffff", surface_container_low="#fff1f4",
            surface_container="#fbeaee", surface_container_high="#f5e2e7", surface_container_highest="#eedae0",
            outline="#a88a93", outline_variant="#e7cdd5",
            hover="#ffdbe6", on_hover="#401526", background="#fff7f8", on_background="#2c1f23"),
        starship=starship_for("#c85a7c", "#7a8fb8", "#3f6a60", "#6f9a8d", "#c85a7c", "#ba1a1a", "❯"),
    ),
    "solstice": dict(
        name="solstice", mode="dark", title="solstice", palette_base="VMWM Solstice",
        hypr=dict(gaps_in=10, gaps_out=14, border=2, active=["rgb(f0a85a)"], angle=45,
                  inactive="rgba(6a5444aa)", rounding=10, active_opacity=1.0, inactive_opacity=0.94,
                  blur=False, blur_size=3, blur_passes=1, shadow=True, shadow_range=12,
                  shadow_color="0x88000000", bezier=0.9, speed=4),
        bar=dict(position="right", thickness=50, padding=12, spacing=12,
                 margin_ends=90, margin_edge=16, radius=14,
                 opacity=0.90, border="#f0a85a", border_width=1.0, shadow=True, capsule=False,
                 capsule_fill="surface_container", compositor_blur=True, contact_shadow=True,
                 start=["launcher", "workspaces"], center=["clock"],
                 end=UTIL_WIDGETS + ["control-center"]),
        foot=dict(alpha=0.88, term_bg="#14110e", term_fg="#f0dcc6", term_cursor="#f0a85a",
                  term_cursor_text="#14110e", term_sel_bg="#5c3a1a", term_sel_fg="#ffe8d1",
                  ansi_normal=N_SOL, ansi_bright=B_SOL),
        yazi=dict(hl_fg="#24160a", hl_bg="#f0a85a", cwd="#f0a85a", border="#5c3a1a",
                  accent="#a8c686", dim="#8f7668", status="#d5c0b0",
                  sel_fg="#24160a", sel_bg="#e7b277", warn_fg="#2b0b07", warn_bg="#ff8a80"),
        palette=dict(
            primary="#f0a85a", on_primary="#2b1605",
            primary_container="#5c3a1a", on_primary_container="#ffe2c2",
            secondary="#d98c7a", on_secondary="#35100a",
            secondary_container="#5e2f26", on_secondary_container="#ffdad3",
            tertiary="#a8c686", on_tertiary="#1a2a08",
            tertiary_container="#33461c", on_tertiary_container="#dff5c0",
            error="#ff8a80", on_error="#3b0906", error_container="#5a201b", on_error_container="#ffd9d5",
            surface="#1a1410", on_surface="#f5e9dc", surface_variant="#3a2c24", on_surface_variant="#d5c0b0",
            surface_dim="#100c09", surface_bright="#2a211b",
            surface_container_lowest="#0d0906", surface_container_low="#1a1410",
            surface_container="#221a15", surface_container_high="#2b211b", surface_container_highest="#362a23",
            outline="#8f7668", outline_variant="#4a3a30",
            hover="#3a2a1f", on_hover="#f5e9dc", background="#100c09", on_background="#f5e9dc"),
        starship=starship_for("#f0a85a", "#d98c7a", "#ffe2c2", "#a8c686", "#f0a85a", "#ff8a80", "❯"),
    ),
    "atelier": dict(
        name="atelier", mode="light", title="atelier", palette_base="VMWM Atelier",
        hypr=dict(gaps_in=14, gaps_out=20, border=3, active=["rgb(1f4fd1)", "rgb(e2522e)"], angle=90,
                  inactive="rgba(8a817288)", rounding=2, active_opacity=1.0, inactive_opacity=1.0,
                  blur=False, blur_size=3, blur_passes=1, shadow=False, shadow_range=8,
                  shadow_color="0x33000000", bezier=0.9, speed=4),
        bar=dict(position="top", thickness=36, padding=18, spacing=14,
                 margin_ends=360, margin_edge=16, radius=18,
                 opacity=0.94, border="#1e1c18", border_width=1.5, shadow=True, capsule=True,
                 capsule_fill="surface_container", capsule_opacity=0.94, capsule_padding=6.0,
                 capsule_thickness=0.80, compositor_blur=False, contact_shadow=True,
                 start=["launcher", "workspaces"], center=["clock"],
                 end=UTIL_WIDGETS + ["control-center"]),
        foot=dict(alpha=0.96, term_bg="#f4efe6", term_fg="#1e1c18", term_cursor="#1f4fd1",
                  term_cursor_text="#f4efe6", term_sel_bg="#d7e0ff", term_sel_fg="#0a1a55",
                  ansi_normal=N_ATELIER, ansi_bright=B_ATELIER),
        yazi=dict(hl_fg="#ffffff", hl_bg="#1f4fd1", cwd="#1f4fd1", border="#d6cbbb",
                  accent="#e2522e", dim="#8a8172", status="#5c564c",
                  sel_fg="#ffffff", sel_bg="#e2522e", warn_fg="#ffffff", warn_bg="#ba1a1a"),
        palette=dict(
            primary="#1f4fd1", on_primary="#ffffff",
            primary_container="#d7e0ff", on_primary_container="#0a1a55",
            secondary="#e2522e", on_secondary="#ffffff",
            secondary_container="#ffd9cc", on_secondary_container="#541507",
            tertiary="#e3b23c", on_tertiary="#2b1f00",
            tertiary_container="#ffe6a3", on_tertiary_container="#3d2c00",
            error="#ba1a1a", on_error="#ffffff", error_container="#ffdad6", on_error_container="#410002",
            surface="#f4efe6", on_surface="#1e1c18", surface_variant="#e8dfd0", on_surface_variant="#5c564c",
            surface_dim="#e6ddcf", surface_bright="#fbf8f2",
            surface_container_lowest="#fbf8f2", surface_container_low="#efe8dc",
            surface_container="#ece4d6", surface_container_high="#e5dbcb", surface_container_highest="#dcd0be",
            outline="#8a8172", outline_variant="#d6cbbb",
            hover="#e5dccb", on_hover="#1e1c18", background="#f4efe6", on_background="#1e1c18"),
        starship=starship_for("#1f4fd1", "#e2522e", "#3d2c00", "#8b5fbf", "#1f4fd1", "#ba1a1a", "❯"),
    ),
    "islands": dict(
        name="islands", mode="dark", title="islands", palette_base="VMWM Islands",
        hypr=dict(gaps_in=12, gaps_out=18, border=2, active=["rgb(d3a6ff)", "rgb(8be9c7)"], angle=60,
                  inactive="rgba(3a2a5c88)", rounding=16, active_opacity=1.0, inactive_opacity=0.92,
                  blur=True, blur_size=4, blur_passes=2, shadow=True, shadow_range=18,
                  shadow_color="0x88000000", bezier=0.9, speed=4),
        bar=dict(position="top", thickness=44, padding=12, spacing=10,
                 margin_ends=520, margin_edge=18, radius=22,
                 opacity=0.0, border="#d3a6ff", border_width=0.0, shadow=False, capsule=False,
                 compositor_blur=False, contact_shadow=False,
                 start=["launcher", "workspaces"], center=["clock"],
                 end=["themeswitch", "control-center"]),
        foot=dict(alpha=0.88, term_bg="#100a1f", term_fg="#e8def8", term_cursor="#d3a6ff",
                  term_cursor_text="#100a1f", term_sel_bg="#4a2c6b", term_sel_fg="#f0dcff",
                  ansi_normal=N_ISLAND, ansi_bright=B_ISLAND),
        yazi=dict(hl_fg="#100a1f", hl_bg="#d3a6ff", cwd="#8be9c7", border="#3a2a5c",
                  accent="#ff7b9c", dim="#8a7aa8", status="#aeb9ff",
                  sel_fg="#100a1f", sel_bg="#8be9c7", warn_fg="#2a0810", warn_bg="#ff7b9c"),
        palette=dict(
            primary="#d3a6ff", on_primary="#25103f",
            primary_container="#4a2c6b", on_primary_container="#f0dcff",
            secondary="#8be9c7", on_secondary="#03221c",
            secondary_container="#1c5b54", on_secondary_container="#d6fff2",
            tertiary="#8a9bff", on_tertiary="#0d1740",
            tertiary_container="#2c3a78", on_tertiary_container="#dde4ff",
            error="#ff7b9c", on_error="#3a0816", error_container="#5a1a34", on_error_container="#ffd7e2",
            surface="#100a1f", on_surface="#e8def8", surface_variant="#2a1f45", on_surface_variant="#c8b8e8",
            surface_dim="#080512", surface_bright="#1e1535",
            surface_container_lowest="#080512", surface_container_low="#130d24",
            surface_container="#18112c", surface_container_high="#201636", surface_container_highest="#2a1f45",
            outline="#7a68a8", outline_variant="#3a2a5c",
            hover="#2a1f45", on_hover="#e8def8", background="#080512", on_background="#e8def8"),
        starship=starship_for("#d3a6ff", "#8be9c7", "#f0dcff", "#8a9bff", "#8be9c7", "#ff7b9c", "❯"),
    ),
    "lagoon": dict(
        name="lagoon", mode="light", title="lagoon", palette_base="VMWM Lagoon",
        hypr=dict(gaps_in=10, gaps_out=16, border=2, active=["rgb(3b82c4)"], angle=45,
                  inactive="rgba(9bb8d488)", rounding=18, active_opacity=1.0, inactive_opacity=0.96,
                  blur=True, blur_size=4, blur_passes=1, shadow=True, shadow_range=14,
                  shadow_color="0x26000000", bezier=0.9, speed=4),
        bar=dict(position="top", thickness=42, padding=14, spacing=12,
                 margin_ends=500, margin_edge=14, radius=21,
                 opacity=0.64, border="#ffffff", border_width=1.0, shadow=True, capsule=True,
                 capsule_fill="surface_container", capsule_opacity=0.72, capsule_padding=8.0,
                 capsule_thickness=0.84, compositor_blur=True, contact_shadow=True,
                 start=["launcher", "workspaces"], center=["clock"],
                 end=UTIL_WIDGETS + ["control-center"]),
        foot=dict(alpha=0.92, term_bg="#f4fbff", term_fg="#1f2a37", term_cursor="#3b82c4",
                  term_cursor_text="#f4fbff", term_sel_bg="#cfe7fb", term_sel_fg="#12324f",
                  ansi_normal=N_LAGOON, ansi_bright=B_LAGOON),
        yazi=dict(hl_fg="#f4fbff", hl_bg="#3b82c4", cwd="#3b82c4", border="#cfe0ee",
                  accent="#d15b7c", dim="#7f93a8", status="#4b637a",
                  sel_fg="#f4fbff", sel_bg="#d15b7c", warn_fg="#ffffff", warn_bg="#ba1a1a"),
        palette=dict(
            primary="#3b82c4", on_primary="#ffffff",
            primary_container="#d5e9fb", on_primary_container="#0d2f4f",
            secondary="#d15b7c", on_secondary="#ffffff",
            secondary_container="#ffd9e3", on_secondary_container="#54152a",
            tertiary="#4f9aa8", on_tertiary="#ffffff",
            tertiary_container="#ceeef2", on_tertiary_container="#123a42",
            error="#ba1a1a", on_error="#ffffff", error_container="#ffdad6", on_error_container="#410002",
            surface="#f4fbff", on_surface="#1f2a37", surface_variant="#e1edf6", on_surface_variant="#4b637a",
            surface_dim="#dcebf4", surface_bright="#ffffff",
            surface_container_lowest="#ffffff", surface_container_low="#eff7fc",
            surface_container="#e8f2fa", surface_container_high="#dfecf6", surface_container_highest="#d4e4f0",
            outline="#7f93a8", outline_variant="#cfe0ee",
            hover="#d8eaf8", on_hover="#0d2f4f", background="#f4fbff", on_background="#1f2a37"),
        starship=starship_for("#3b82c4", "#d15b7c", "#123a42", "#4f9aa8", "#3b82c4", "#ba1a1a", "❯"),
    ),
    "paper": dict(
        name="paper", mode="light", title="paper", palette_base="VMWM Paper",
        hypr=dict(gaps_in=12, gaps_out=18, border=2, active=["rgb(b5532f)"], angle=45,
                  inactive="rgba(786450aa)", rounding=2, active_opacity=1.0, inactive_opacity=1.0,
                  blur=False, blur_size=3, blur_passes=1, shadow=False, shadow_range=8,
                  shadow_color="0x22000000", bezier=0.9, speed=4),
        bar=dict(position="top", thickness=30, padding=12, spacing=10,
                 margin_ends=0, margin_edge=0, radius=0,
                 opacity=0.0, border="#b8ad9d", border_width=0.0, shadow=False, capsule=False,
                 compositor_blur=False, contact_shadow=False,
                 start=["launcher", "workspaces"], center=["clock"],
                 end=UTIL_WIDGETS + ["control-center"]),
        foot=dict(alpha=0.95, term_bg="#f2ebdf", term_fg="#2b2620", term_cursor="#b5532f",
                  term_cursor_text="#f2ebdf", term_sel_bg="#e2d6c2", term_sel_fg="#2b2620",
                  ansi_normal=N_PAPER, ansi_bright=B_PAPER),
        yazi=dict(hl_fg="#fffaf0", hl_bg="#b5532f", cwd="#b5532f", border="#d8ccb8",
                  accent="#6b7a4f", dim="#8f8372", status="#5c5548",
                  sel_fg="#fffaf0", sel_bg="#6b7a4f", warn_fg="#fffaf0", warn_bg="#ba1a1a"),
        palette=dict(
            primary="#b5532f", on_primary="#fff8f2",
            primary_container="#ffd9c9", on_primary_container="#3f1306",
            secondary="#6b7a4f", on_secondary="#f7ffe9",
            secondary_container="#dbe6c4", on_secondary_container="#202a0d",
            tertiary="#5a6f8f", on_tertiary="#f7faff",
            tertiary_container="#d7e2f5", on_tertiary_container="#142033",
            error="#ba1a1a", on_error="#ffffff", error_container="#ffdad6", on_error_container="#410002",
            surface="#f2ebdf", on_surface="#2b2620", surface_variant="#e6dccb", on_surface_variant="#5c5548",
            surface_dim="#e2d7c6", surface_bright="#fbf7f0",
            surface_container_lowest="#fbf7f0", surface_container_low="#ede5d7",
            surface_container="#e8ded0", surface_container_high="#e1d6c6", surface_container_highest="#d8ccb8",
            outline="#8f8372", outline_variant="#d8ccb8",
            hover="#e6dccb", on_hover="#2b2620", background="#f2ebdf", on_background="#2b2620"),
        starship=starship_for("#b5532f", "#6b7a4f", "#3f1306", "#5a6f8f", "#b5532f", "#ba1a1a", "❯"),
    ),
    "folio": dict(
        name="folio", mode="light", title="folio", palette_base="VMWM Folio",
        hypr=dict(gaps_in=10, gaps_out=16, border=2, active=["rgb(6f7f6a)"], angle=45,
                  inactive="rgba(6f7f6a88)", rounding=8, active_opacity=1.0, inactive_opacity=1.0,
                  blur=False, blur_size=3, blur_passes=1, shadow=False, shadow_range=8,
                  shadow_color="0x22000000", bezier=0.9, speed=4),
        bar=dict(position="top", thickness=30, padding=16, spacing=12,
                 margin_ends=0, margin_edge=0, radius=0,
                 opacity=0.0, border="#dcd4c6", border_width=0.0, shadow=False, capsule=False,
                 compositor_blur=False, contact_shadow=False,
                 start=["launcher", "workspaces"], center=["clock"],
                 end=UTIL_WIDGETS + ["control-center"]),
        foot=dict(alpha=0.95, term_bg="#f7f3ec", term_fg="#2b2823", term_cursor="#6f7f6a",
                  term_cursor_text="#f7f3ec", term_sel_bg="#e3dccf", term_sel_fg="#2b2823",
                  ansi_normal=N_FOLIO, ansi_bright=B_FOLIO),
        yazi=dict(hl_fg="#fffaf0", hl_bg="#6f7f6a", cwd="#6f7f6a", border="#dcd4c6",
                  accent="#b4677c", dim="#8f877b", status="#5c5548",
                  sel_fg="#fffaf0", sel_bg="#b4677c", warn_fg="#fffaf0", warn_bg="#ba1a1a"),
        palette=dict(
            primary="#6f7f6a", on_primary="#f8fff5",
            primary_container="#dbe6d5", on_primary_container="#233022",
            secondary="#b4677c", on_secondary="#fff7f9",
            secondary_container="#f6dbe2", on_secondary_container="#4a1f2b",
            tertiary="#5a6f8f", on_tertiary="#f7faff",
            tertiary_container="#d7e2f2", on_tertiary_container="#172437",
            error="#ba1a1a", on_error="#ffffff", error_container="#ffdad6", on_error_container="#410002",
            surface="#f7f3ec", on_surface="#2b2823", surface_variant="#eae4d9", on_surface_variant="#5c5548",
            surface_dim="#e8e1d5", surface_bright="#fffdf8",
            surface_container_lowest="#fffdf8", surface_container_low="#f1ece3",
            surface_container="#ece6dc", surface_container_high="#e5ded2", surface_container_highest="#dcd4c6",
            outline="#8f877b", outline_variant="#dcd4c6",
            hover="#eae4d9", on_hover="#2b2823", background="#f7f3ec", on_background="#2b2823"),
        starship=starship_for("#6f7f6a", "#b4677c", "#233022", "#5a6f8f", "#6f7f6a", "#ba1a1a", "❯"),
    ),
    "aubergine": dict(
        name="aubergine", mode="dark", title="aubergine", palette_base="VMWM Aubergine",
        hypr=dict(gaps_in=8, gaps_out=12, border=2, active=["rgb(e95420)"], angle=45,
                  inactive="rgba(77216f88)", rounding=14, active_opacity=1.0, inactive_opacity=0.94,
                  blur=True, blur_size=4, blur_passes=1, shadow=True, shadow_range=14,
                  shadow_color="0x88000000", bezier=0.9, speed=4),
        bar=dict(position="top", thickness=30, padding=14, spacing=10,
                 margin_ends=0, margin_edge=0, radius=0,
                 opacity=0.96, border="#77216f", border_width=0.0, shadow=False, capsule=False,
                 compositor_blur=False, contact_shadow=False,
                 start=["launcher", "workspaces"], center=["clock"],
                 end=UTIL_WIDGETS + ["control-center"]),
        foot=dict(alpha=0.90, term_bg="#211a26", term_fg="#f2e9f2", term_cursor="#e95420",
                  term_cursor_text="#211a26", term_sel_bg="#5e2750", term_sel_fg="#fbe4f7",
                  ansi_normal=N_AUBERGINE, ansi_bright=B_AUBERGINE),
        yazi=dict(hl_fg="#1a1020", hl_bg="#e95420", cwd="#e95420", border="#5e2750",
                  accent="#b563b0", dim="#8f7f99", status="#d0c2d4",
                  sel_fg="#1a1020", sel_bg="#f0c674", warn_fg="#2b0b07", warn_bg="#ff6b6b"),
        palette=dict(
            primary="#e95420", on_primary="#ffffff",
            primary_container="#77216f", on_primary_container="#fbe4f7",
            secondary="#b563b0", on_secondary="#23102b",
            secondary_container="#5e2750", on_secondary_container="#f0e0ff",
            tertiary="#f0c674", on_tertiary="#2b1f00",
            tertiary_container="#57431b", on_tertiary_container="#ffeab8",
            error="#ff6b6b", on_error="#2b0505", error_container="#5a1a1a", on_error_container="#ffd6d6",
            surface="#211a26", on_surface="#f2e9f2", surface_variant="#352b3f", on_surface_variant="#d0c2d4",
            surface_dim="#15101b", surface_bright="#2e2536",
            surface_container_lowest="#15101b", surface_container_low="#1a1521",
            surface_container="#211a28", surface_container_high="#282031", surface_container_highest="#382c44",
            outline="#8f7f99", outline_variant="#4b3d57",
            hover="#3d2f4b", on_hover="#f2e9f2", background="#15101b", on_background="#f2e9f2"),
        starship=starship_for("#e95420", "#b563b0", "#fbe4f7", "#f0c674", "#e95420", "#ff6b6b", "❯"),
    ),
    "luna": dict(
        name="luna", mode="dark", title="luna", palette_base="VMWM Luna",
        hypr=dict(gaps_in=4, gaps_out=8, border=2, active=["rgb(245edb)"], angle=45,
                  inactive="rgba(245edb88)", rounding=0, active_opacity=1.0, inactive_opacity=0.96,
                  blur=False, blur_size=3, blur_passes=1, shadow=False, shadow_range=8,
                  shadow_color="0x88000000", bezier=0.9, speed=4),
        bar=dict(position="bottom", thickness=44, padding=12, spacing=8,
                 margin_ends=0, margin_edge=0, radius=0,
                 opacity=0.96, border="#0a2a8a", border_width=1.0, shadow=False, capsule=False,
                 compositor_blur=False, contact_shadow=False,
                 start=["launcher", "workspaces"], center=[],
                 end=UTIL_WIDGETS + ["control-center", "clock"]),
        foot=dict(alpha=0.94, term_bg="#0d2460", term_fg="#f4f7ff", term_cursor="#3c9a3c",
                  term_cursor_text="#0d2460", term_sel_bg="#245edb", term_sel_fg="#ffffff",
                  ansi_normal=N_LUNA, ansi_bright=B_LUNA),
        yazi=dict(hl_fg="#ffffff", hl_bg="#245edb", cwd="#3c9a3c", border="#0a2a8a",
                  accent="#3c9a3c", dim="#7fa8ff", status="#d0dcff",
                  sel_fg="#0d2460", sel_bg="#e8a33d", warn_fg="#ffffff", warn_bg="#d0342c"),
        palette=dict(
            primary="#245edb", on_primary="#ffffff",
            primary_container="#1c4bb8", on_primary_container="#e8f0ff",
            secondary="#3c9a3c", on_secondary="#ffffff",
            secondary_container="#2a6e2a", on_secondary_container="#d5f0d0",
            tertiary="#e8a33d", on_tertiary="#2b1f00",
            tertiary_container="#5c3d00", on_tertiary_container="#ffe7b8",
            error="#ff6b6b", on_error="#2b0505", error_container="#5a1a1a", on_error_container="#ffd6d6",
            surface="#17358c", on_surface="#f4f7ff", surface_variant="#2a4fb0", on_surface_variant="#d0dcff",
            surface_dim="#0d2460", surface_bright="#1b3f9e",
            surface_container_lowest="#0a1b49", surface_container_low="#102a75",
            surface_container="#245edb", surface_container_high="#2f6fe8", surface_container_highest="#3b7ff2",
            outline="#7fa8ff", outline_variant="#3a62c0",
            hover="#3b7ff2", on_hover="#ffffff", background="#0d2460", on_background="#f4f7ff"),
        starship=starship_for("#3c9a3c", "#245edb", "#f4f7ff", "#e8a33d", "#3c9a3c", "#ff6b6b", "❯"),
    ),
    "mica": dict(
        name="mica", mode="dark", title="mica", palette_base="VMWM Mica",
        hypr=dict(gaps_in=8, gaps_out=12, border=2, active=["rgb(0078d4)"], angle=45,
                  inactive="rgba(4a4a5088)", rounding=12, active_opacity=1.0, inactive_opacity=0.94,
                  blur=True, blur_size=4, blur_passes=1, shadow=True, shadow_range=14,
                  shadow_color="0x88000000", bezier=0.9, speed=4),
        bar=dict(position="bottom", thickness=46, padding=16, spacing=12,
                 margin_ends=480, margin_edge=12, radius=23,
                 opacity=0.78, border="#3a3a3e", border_width=1.0, shadow=True, capsule=True,
                 capsule_fill="surface_container", capsule_opacity=0.65, capsule_padding=8.0,
                 capsule_thickness=0.82, compositor_blur=True, contact_shadow=True,
                 start=["launcher", "workspaces"], center=["clock"],
                 end=UTIL_WIDGETS + ["control-center"]),
        foot=dict(alpha=0.92, term_bg="#0c0c0d", term_fg="#f3f3f3", term_cursor="#0078d4",
                  term_cursor_text="#0c0c0d", term_sel_bg="#1f3a5a", term_sel_fg="#ffffff",
                  ansi_normal=N_MICA, ansi_bright=B_MICA),
        yazi=dict(hl_fg="#ffffff", hl_bg="#0078d4", cwd="#50e6ff", border="#2d2d30",
                  accent="#0078d4", dim="#8a8a92", status="#c9c9ce",
                  sel_fg="#0c0c0d", sel_bg="#50e6ff", warn_fg="#ffffff", warn_bg="#e81123"),
        palette=dict(
            primary="#0078d4", on_primary="#ffffff",
            primary_container="#0f4b7a", on_primary_container="#d6eaff",
            secondary="#50e6ff", on_secondary="#04262b",
            secondary_container="#124b56", on_secondary_container="#d2fbff",
            tertiary="#8a5cf6", on_tertiary="#ffffff",
            tertiary_container="#3d2a78", on_tertiary_container="#e5dcff",
            error="#ff6b6b", on_error="#2b0505", error_container="#5a1a1a", on_error_container="#ffd6d6",
            surface="#202020", on_surface="#f3f3f3", surface_variant="#2d2d30", on_surface_variant="#c9c9ce",
            surface_dim="#161616", surface_bright="#2a2a2d",
            surface_container_lowest="#121212", surface_container_low="#1b1b1d",
            surface_container="#262628", surface_container_high="#2f2f32", surface_container_highest="#3a3a3e",
            outline="#8a8a92", outline_variant="#4a4a50",
            hover="#333338", on_hover="#ffffff", background="#18181b", on_background="#f3f3f3"),
        starship=starship_for("#50e6ff", "#0078d4", "#d6eaff", "#8a5cf6", "#0078d4", "#ff6b6b", "❯"),
    ),
    "aqua": dict(
        name="aqua", mode="light", title="aqua", palette_base="VMWM Aqua",
        hypr=dict(gaps_in=10, gaps_out=16, border=2, active=["rgb(007aff)"], angle=45,
                  inactive="rgba(8e8e9388)", rounding=14, active_opacity=1.0, inactive_opacity=0.96,
                  blur=True, blur_size=4, blur_passes=1, shadow=True, shadow_range=14,
                  shadow_color="0x26000000", bezier=0.9, speed=4),
        bar=dict(position="top", thickness=28, padding=14, spacing=10,
                 margin_ends=0, margin_edge=0, radius=0,
                 opacity=0.72, border="#ffffff", border_width=0.0, shadow=False, capsule=False,
                 compositor_blur=True, contact_shadow=False,
                 start=["launcher", "workspaces"], center=[],
                 end=UTIL_WIDGETS + ["control-center", "clock"]),
        foot=dict(alpha=0.96, term_bg="#f5f5f7", term_fg="#1d1d1f", term_cursor="#007aff",
                  term_cursor_text="#f5f5f7", term_sel_bg="#d6e8ff", term_sel_fg="#003a80",
                  ansi_normal=N_AQUA, ansi_bright=B_AQUA),
        yazi=dict(hl_fg="#ffffff", hl_bg="#007aff", cwd="#007aff", border="#d0d0d6",
                  accent="#af52de", dim="#8e8e93", status="#515154",
                  sel_fg="#ffffff", sel_bg="#af52de", warn_fg="#ffffff", warn_bg="#ff3b30"),
        palette=dict(
            primary="#007aff", on_primary="#ffffff",
            primary_container="#d6e8ff", on_primary_container="#003a80",
            secondary="#5a5a60", on_secondary="#ffffff",
            secondary_container="#e3e3e8", on_secondary_container="#2a2a2e",
            tertiary="#ff9500", on_tertiary="#ffffff",
            tertiary_container="#ffe2bf", on_tertiary_container="#4a2600",
            error="#ff3b30", on_error="#ffffff", error_container="#ffdad6", on_error_container="#410002",
            surface="#f5f5f7", on_surface="#1d1d1f", surface_variant="#e8e8ed", on_surface_variant="#515154",
            surface_dim="#e2e2e7", surface_bright="#ffffff",
            surface_container_lowest="#ffffff", surface_container_low="#f5f5f7",
            surface_container="#ececf0", surface_container_high="#e3e3e8", surface_container_highest="#d8d8de",
            outline="#8e8e93", outline_variant="#d0d0d6",
            hover="#d6e8ff", on_hover="#003a80", background="#f5f5f7", on_background="#1d1d1f"),
        starship=starship_for("#007aff", "#af52de", "#003a80", "#ff9500", "#007aff", "#ff3b30", "❯"),
    ),

}

# Per-theme animation feel + lock screen widgets (Noctalia [lockscreen] /
# [lockscreen_widgets]). Output connector on the lab VM is "Virtual-1".
EXTRA = {
    "hacker": dict(
        anim=dict(curve=(0.05, 0.95, 0.1, 1.0), speed=2, popin="popin 75%",
                  ws="slidevert", ws_speed=2),
        lock=dict(
            transition='[ "crt" ]', duration=300, tint_color="#020604",
            tint_intensity=0.50, blur_intensity=0.30,
            widgets='''[lockscreen_widgets.widget.lock_clock]
type = "clock"
output = "Virtual-1"
cx = 640.0
cy = 215.0
box_width = 560.0
box_height = 170.0
rotation = 0.0

[lockscreen_widgets.widget.lock_clock.settings]
clock_style = "digital"
format = "[ %H:%M:%S ]"
color = "#00ff66"
background = false
shadow = false

[lockscreen_widgets.widget.lock_label]
type = "label"
output = "Virtual-1"
cx = 250.0
cy = 62.0
box_width = 390.0
box_height = 70.0
rotation = 0.0

[lockscreen_widgets.widget.lock_label.settings]
title = "root@vmwm:~#"
description = "SYSTEM LOCKED // press any key to authenticate"
color = "#00ff66"
background = false
shadow = false

[lockscreen_widgets.widget.lock_date]
type = "clock"
output = "Virtual-1"
cx = 1110.0
cy = 60.0
box_width = 220.0
box_height = 60.0
rotation = 0.0

[lockscreen_widgets.widget.lock_date.settings]
clock_style = "digital"
format = "{:%Y-%m-%d}"
color = "#00ffc8"
background = false
shadow = false
'''),
    ),
    "bw": dict(
        anim=dict(curve=(0.0, 0.0, 1.0, 1.0), speed=2, popin="",
                  ws="fade", ws_speed=2),
        lock=dict(
            transition='[ "fade" ]', duration=300, tint_color="#050505",
            tint_intensity=0.45, blur_intensity=0.50,
            widgets='''[lockscreen_widgets.widget.lock_clock]
type = "clock"
output = "Virtual-1"
cx = 640.0
cy = 235.0
box_width = 300.0
box_height = 300.0
rotation = 0.0

[lockscreen_widgets.widget.lock_clock.settings]
clock_style = "analog"
circle = true
show_seconds = false
color = "#ffffff"
background = false
shadow = false

[lockscreen_widgets.widget.lock_label]
type = "label"
output = "Virtual-1"
cx = 165.0
cy = 58.0
box_width = 280.0
box_height = 64.0
rotation = 0.0

[lockscreen_widgets.widget.lock_label.settings]
title = "BLACK / WHITE"
description = "vmwm · monochrome"
color = "#ffffff"
background = false
shadow = false
'''),
    ),
    "simple": dict(
        anim=dict(curve=(0.25, 1.0, 0.5, 1.0), speed=2, popin="popin 95%",
                  ws="slidevert", ws_speed=2),
        lock=dict(
            transition='[ "fade" ]', duration=300, tint_color="#f7f9fb",
            tint_intensity=0.55, blur_intensity=0.60,
            widgets='''[lockscreen_widgets.widget.lock_clock]
type = "clock"
output = "Virtual-1"
cx = 640.0
cy = 200.0
box_width = 560.0
box_height = 110.0
rotation = 0.0

[lockscreen_widgets.widget.lock_clock.settings]
clock_style = "digital"
format = "{:%A %d %B · %H:%M}"
color = "#26313c"
background = true
background_color = "#ffffff"
background_opacity = 0.82
background_radius = 6.0
background_padding = 16.0
shadow = false

[lockscreen_widgets.widget.lock_label]
type = "label"
output = "Virtual-1"
cx = 190.0
cy = 58.0
box_width = 300.0
box_height = 64.0
rotation = 0.0

[lockscreen_widgets.widget.lock_label.settings]
title = "less, but better."
description = "vmwm · simple"
color = "#4f7ca8"
background = false
shadow = false
'''),
    ),
    "old-era": dict(
        anim=dict(curve=(0.3, 0.9, 0.35, 1.0), speed=2, popin="popin 90%",
                  ws="slide", ws_speed=2),
        lock=dict(
            transition='[ "pixel" ]', duration=300, tint_color="#17122b",
            tint_intensity=0.55, blur_intensity=0.25,
            widgets='''[lockscreen_widgets.widget.lock_clock]
type = "clock"
output = "Virtual-1"
cx = 640.0
cy = 200.0
box_width = 380.0
box_height = 150.0
rotation = 0.0

[lockscreen_widgets.widget.lock_clock.settings]
clock_style = "digital"
format = "%H:%M"
color = "#ffb347"
background = true
background_color = "#17122b"
background_opacity = 0.82
background_radius = 0.0
background_padding = 18.0
font_family = "JetBrainsMono Nerd Font"
shadow = true

[lockscreen_widgets.widget.lock_date]
type = "clock"
output = "Virtual-1"
cx = 640.0
cy = 300.0
box_width = 320.0
box_height = 50.0
rotation = 0.0

[lockscreen_widgets.widget.lock_date.settings]
clock_style = "digital"
format = "{:%Y · %m · %d}"
color = "#ffd166"
background = false
shadow = true

[lockscreen_widgets.widget.lock_label]
type = "label"
output = "Virtual-1"
cx = 175.0
cy = 62.0
box_width = 310.0
box_height = 84.0
rotation = 0.0

[lockscreen_widgets.widget.lock_label.settings]
title = "OLD ERA"
description = "the castle sleeps — press any key"
color = "#ffe8bd"
background = true
background_color = "#1f1838"
background_opacity = 0.80
background_radius = 0.0
background_padding = 12.0
shadow = true
'''),
    ),
    "aurora": dict(
        anim=dict(enabled=False),
        ui=dict(
            launcher_layout="full", launcher_search="top", sidebar="compact",
            panel=dict(transparency="glass", cc_placement="floating", cc_position="top-right",
                       launcher_placement="floating", launcher_position="center",
                       shadow=True, borders=True, border_color="primary", border_width=1.0),
            control_center=dict(width=520, show_shortcut_labels=False, hidden_tabs=["weather"]),
            dock=dict(position="left", launcher_position="start",
                      pinned=["foot", "yazi", "thunar", "ladybird"],
                      icon_size=42, background_opacity=0.58, border="#8be9c7", border_width=1.0,
                      radius=24, item_spacing=8, magnification=True, reserve_space=True),
            clocks={
                "hero_time": dict(cx=1700.0, cy=1000.0, box_width=380.0, box_height=130.0,
                                  format="%H:%M", color="#8be9c7", background=False, shadow=True),
                "hero_date": dict(cx=1700.0, cy=1080.0, box_width=380.0, box_height=48.0,
                                  format="%A, %d %B", color="#d6fff2", background=False, shadow=True),
            }),
        lock=dict(
            transition='[ "fade" ]', duration=0, tint_color="#040b11",
            tint_intensity=0.55, blur_intensity=0.55,
            widgets='''[lockscreen_widgets.widget.lock_clock]
type = "clock"
output = "Virtual-1"
cx = 640.0
cy = 350.0
box_width = 460.0
box_height = 140.0
rotation = 0.0

[lockscreen_widgets.widget.lock_clock.settings]
clock_style = "digital"
format = "%H:%M"
color = "#8be9c7"
background = true
background_color = "#07111a"
background_opacity = 0.72
background_radius = 28.0
background_padding = 18.0
shadow = true

[lockscreen_widgets.widget.lock_label]
type = "label"
output = "Virtual-1"
cx = 640.0
cy = 445.0
box_width = 460.0
box_height = 52.0
rotation = 0.0

[lockscreen_widgets.widget.lock_label.settings]
title = "AURORA"
description = "glass · calm · press any key"
color = "#b5cbdc"
background = false
shadow = true
'''),
    ),
    "sakura": dict(
        anim=dict(enabled=False),
        ui=dict(
            launcher_layout="simple", launcher_search="bottom", sidebar="compact",
            panel=dict(transparency="soft", cc_placement="floating", cc_position="bottom-right",
                       launcher_placement="floating", launcher_position="center",
                       shadow=True, borders=True, border_color="primary", border_width=1.0),
            control_center=dict(width=500, show_shortcut_labels=False, hidden_tabs=["weather"]),
            dock=dict(position="right", launcher_position="end",
                      pinned=["foot", "yazi", "thunar", "ladybird"],
                      icon_size=42, background_opacity=0.78, border="#ffffff", border_width=1.0,
                      radius=24, item_spacing=8, magnification=True, reserve_space=True),
            clocks={
                "hero_time": dict(cx=1660.0, cy=1000.0, box_width=380.0, box_height=130.0,
                                  format="%H:%M", color="#c85a7c", background=True,
                                  background_color="#fff7f8", background_opacity=0.80,
                                  background_radius=24.0, background_padding=10.0, shadow=False),
                "hero_date": dict(cx=1660.0, cy=1080.0, box_width=380.0, box_height=48.0,
                                  format="%A, %d %B", color="#5d494f", background=False, shadow=False),
            }),
        lock=dict(
            transition='[ "fade" ]', duration=0, tint_color="#fff7f8",
            tint_intensity=0.55, blur_intensity=0.55,
            widgets='''[lockscreen_widgets.widget.lock_clock]
type = "clock"
output = "Virtual-1"
cx = 640.0
cy = 350.0
box_width = 420.0
box_height = 130.0
rotation = 0.0

[lockscreen_widgets.widget.lock_clock.settings]
clock_style = "digital"
format = "{:%H:%M}"
color = "#c85a7c"
background = true
background_color = "#fff7f8"
background_opacity = 0.84
background_radius = 30.0
background_padding = 18.0
shadow = false

[lockscreen_widgets.widget.lock_label]
type = "label"
output = "Virtual-1"
cx = 640.0
cy = 440.0
box_width = 420.0
box_height = 52.0
rotation = 0.0

[lockscreen_widgets.widget.lock_label.settings]
title = "SAKURA"
description = "soft bloom · press any key"
color = "#5d494f"
background = false
shadow = false
'''),
    ),
    "solstice": dict(
        anim=dict(enabled=False),
        ui=dict(
            launcher_layout="full", sidebar="full",
            panel=dict(transparency="glass", cc_placement="floating", cc_position="center-right",
                       launcher_placement="floating", launcher_position="center",
                       shadow=True, borders=True, border_color="primary", border_width=1.0),
            control_center=dict(width=560, show_shortcut_labels=True, hidden_tabs=["weather"]),
            dock=dict(position="bottom", launcher_position="end",
                      pinned=["foot", "yazi", "thunar", "ladybird"],
                      icon_size=44, background_opacity=0.82, border="#f0a85a", border_width=1.0,
                      radius=18, item_spacing=8, magnification=True, reserve_space=True),
            clocks={
                "hero_time": dict(cx=260.0, cy=1000.0, box_width=360.0, box_height=130.0,
                                  format="%H:%M", color="#f0a85a", background=True,
                                  background_color="#1a1410", background_opacity=0.72,
                                  background_radius=18.0, background_padding=10.0, shadow=True),
                "hero_date": dict(cx=260.0, cy=1080.0, box_width=360.0, box_height=48.0,
                                  format="%A, %d %B", color="#f5e9dc", background=False, shadow=True),
            }),
        lock=dict(
            transition='[ "fade" ]', duration=0, tint_color="#100c09",
            tint_intensity=0.55, blur_intensity=0.35,
            widgets='''[lockscreen_widgets.widget.lock_clock]
type = "clock"
output = "Virtual-1"
cx = 640.0
cy = 350.0
box_width = 380.0
box_height = 130.0
rotation = 0.0

[lockscreen_widgets.widget.lock_clock.settings]
clock_style = "digital"
format = "%H:%M"
color = "#f0a85a"
background = true
background_color = "#1a1410"
background_opacity = 0.86
background_radius = 12.0
background_padding = 18.0
shadow = true

[lockscreen_widgets.widget.lock_label]
type = "label"
output = "Virtual-1"
cx = 640.0
cy = 440.0
box_width = 420.0
box_height = 52.0
rotation = 0.0

[lockscreen_widgets.widget.lock_label.settings]
title = "SOLSTICE"
description = "warm dune · press any key"
color = "#f5e9dc"
background = false
shadow = true
'''),
    ),
    "atelier": dict(
        anim=dict(enabled=False),
        ui=dict(
            launcher_layout="simple", launcher_search="top", sidebar="none",
            panel=dict(transparency="soft", cc_placement="floating", cc_position="top-right",
                       launcher_placement="floating", launcher_position="center",
                       shadow=True, borders=True, border_color="primary", border_width=1.5),
            control_center=dict(width=480, show_shortcut_labels=False, hidden_tabs=["weather"]),
            dock=dict(position="left", launcher_position="end",
                      pinned=["foot", "yazi", "thunar", "ladybird"],
                      icon_size=42, background_opacity=0.90, border="#1e1c18", border_width=1.5,
                      radius=12, item_spacing=6, magnification=False, reserve_space=True),
            clocks={
                "hero_time": dict(cx=1700.0, cy=990.0, box_width=380.0, box_height=130.0,
                                  format="%H:%M", color="#1f4fd1", background=False, shadow=False),
                "hero_date": dict(cx=1700.0, cy=1080.0, box_width=380.0, box_height=48.0,
                                  format="%A, %d %B", color="#e2522e", background=False, shadow=False),
            }),
        lock=dict(
            transition='[ "fade" ]', duration=0, tint_color="#f4efe6",
            tint_intensity=0.55, blur_intensity=0.25,
            widgets='''[lockscreen_widgets.widget.lock_clock]
type = "clock"
output = "Virtual-1"
cx = 640.0
cy = 350.0
box_width = 420.0
box_height = 130.0
rotation = 0.0

[lockscreen_widgets.widget.lock_clock.settings]
clock_style = "digital"
format = "{:%H:%M}"
color = "#1f4fd1"
background = true
background_color = "#f4efe6"
background_opacity = 0.90
background_radius = 8.0
background_padding = 18.0
shadow = false

[lockscreen_widgets.widget.lock_label]
type = "label"
output = "Virtual-1"
cx = 640.0
cy = 440.0
box_width = 420.0
box_height = 52.0
rotation = 0.0

[lockscreen_widgets.widget.lock_label.settings]
title = "ATELIER"
description = "colour studies · press any key"
color = "#1e1c18"
background = false
shadow = false
'''),
    ),
    "islands": dict(
        anim=dict(enabled=False),
        ui=dict(
            launcher_layout="full", launcher_search="top", sidebar="compact",
            panel=dict(transparency="glass", cc_placement="floating", cc_position="top-right",
                       launcher_placement="floating", launcher_position="center",
                       shadow=True, borders=True, border_color="primary", border_width=1.0),
            control_center=dict(width=540, show_shortcut_labels=False, hidden_tabs=["weather"]),
            extra_bars={
                "left": dict(position="left", thickness=56, padding=10, spacing=8,
                             margin_ends=300, margin_edge=18, radius=28,
                             opacity=0.0, border="#d3a6ff", border_width=0.0, shadow=False,
                             start=["screenshot", "annotate"], center=[], end=["session"]),
                "right": dict(position="right", thickness=56, padding=10, spacing=8,
                              margin_ends=300, margin_edge=18, radius=28,
                              opacity=0.0, border="#8be9c7", border_width=0.0, shadow=False,
                              start=["shortcuts"], center=["network"], end=["color_picker"]),
            },
            clocks={
                "hero_time": dict(cx=1700.0, cy=980.0, box_width=380.0, box_height=130.0,
                                  format="%H:%M", color="#d3a6ff", background=False, shadow=True),
                "hero_date": dict(cx=1700.0, cy=1080.0, box_width=380.0, box_height=48.0,
                                  format="%A, %d %B", color="#8be9c7", background=False, shadow=True),
            }),
        lock=dict(
            transition='[ "fade" ]', duration=0, tint_color="#080512",
            tint_intensity=0.55, blur_intensity=0.45,
            widgets='''[lockscreen_widgets.widget.lock_clock]
type = "clock"
output = "Virtual-1"
cx = 640.0
cy = 350.0
box_width = 420.0
box_height = 130.0
rotation = 0.0

[lockscreen_widgets.widget.lock_clock.settings]
clock_style = "digital"
format = "%H:%M"
color = "#d3a6ff"
background = true
background_color = "#100a1f"
background_opacity = 0.72
background_radius = 26.0
background_padding = 18.0
shadow = true

[lockscreen_widgets.widget.lock_label]
type = "label"
output = "Virtual-1"
cx = 640.0
cy = 440.0
box_width = 420.0
box_height = 52.0
rotation = 0.0

[lockscreen_widgets.widget.lock_label.settings]
title = "ISLANDS"
description = "floating · no bar background · press any key"
color = "#c8b8e8"
background = false
shadow = true
'''),
    ),
    "lagoon": dict(
        anim=dict(enabled=False),
        ui=dict(
            launcher_layout="full", launcher_search="bottom", sidebar="compact",
            panel=dict(transparency="glass", cc_placement="floating", cc_position="top-right",
                       launcher_placement="floating", launcher_position="center",
                       shadow=True, borders=True, border_color="primary", border_width=1.0),
            control_center=dict(width=620, show_shortcut_labels=True, hidden_tabs=["weather"]),
            dock=dict(position="bottom", launcher_position="start",
                      pinned=["foot", "yazi", "thunar", "ladybird"],
                      icon_size=46, background_opacity=0.78, border="#ffffff", border_width=1.0,
                      radius=26, margin_edge=18, margin_ends=560,
                      main_axis_padding=16, cross_axis_padding=8,
                      item_spacing=8, magnification=True, show_running=True, show_dots=False,
                      reserve_space=True),
            clocks={
                "hero_time": dict(cx=1680.0, cy=1000.0, box_width=380.0, box_height=130.0,
                                  format="%H:%M", color="#3b82c4", background=True,
                                  background_color="#ffffff", background_opacity=0.76,
                                  background_radius=26.0, background_padding=10.0, shadow=False),
                "hero_date": dict(cx=1680.0, cy=1080.0, box_width=380.0, box_height=48.0,
                                  format="%A, %d %B", color="#d15b7c", background=False, shadow=False),
            }),
        lock=dict(
            transition='[ "fade" ]', duration=0, tint_color="#f4fbff",
            tint_intensity=0.55, blur_intensity=0.55,
            widgets='''[lockscreen_widgets.widget.lock_clock]
type = "clock"
output = "Virtual-1"
cx = 640.0
cy = 350.0
box_width = 420.0
box_height = 130.0
rotation = 0.0

[lockscreen_widgets.widget.lock_clock.settings]
clock_style = "digital"
format = "%H:%M"
color = "#3b82c4"
background = true
background_color = "#ffffff"
background_opacity = 0.82
background_radius = 26.0
background_padding = 18.0
shadow = false

[lockscreen_widgets.widget.lock_label]
type = "label"
output = "Virtual-1"
cx = 640.0
cy = 440.0
box_width = 440.0
box_height = 52.0
rotation = 0.0

[lockscreen_widgets.widget.lock_label.settings]
title = "LAGOON"
description = "big glass control center · press any key"
color = "#4b637a"
background = false
shadow = false
'''),
    ),
    "paper": dict(
        anim=dict(enabled=False),
        ui=dict(
            launcher_layout="simple", launcher_search="top", sidebar="none",
            panel=dict(transparency="soft", cc_placement="floating", cc_position="top-right",
                       launcher_placement="floating", launcher_position="center",
                       shadow=True, borders=True, border_color="primary", border_width=1.0),
            control_center=dict(width=500, show_shortcut_labels=False, hidden_tabs=["weather"]),
            dock=dict(position="left", launcher_position="end",
                      pinned=["foot", "yazi", "thunar", "ladybird"],
                      icon_size=40, background_opacity=0.82, border="#b8ad9d", border_width=1.0,
                      radius=12, margin_edge=16, margin_ends=200,
                      main_axis_padding=10, cross_axis_padding=8,
                      item_spacing=8, magnification=False, show_running=True, show_dots=False,
                      reserve_space=True),
            clocks={
                "hero_time": dict(cx=300.0, cy=1010.0, box_width=400.0, box_height=130.0,
                                  format="%H:%M", color="#2b2620", background=False, shadow=False),
                "hero_date": dict(cx=300.0, cy=1090.0, box_width=400.0, box_height=50.0,
                                  format="%A, %d %B", color="#b5532f", background=False, shadow=False),
            }),
        lock=dict(
            transition='[ "fade" ]', duration=0, tint_color="#f2ebdf",
            tint_intensity=0.55, blur_intensity=0.25,
            widgets='''[lockscreen_widgets.widget.lock_clock]
type = "clock"
output = "Virtual-1"
cx = 640.0
cy = 350.0
box_width = 420.0
box_height = 130.0
rotation = 0.0

[lockscreen_widgets.widget.lock_clock.settings]
clock_style = "digital"
format = "%H:%M"
color = "#2b2620"
background = true
background_color = "#f2ebdf"
background_opacity = 0.90
background_radius = 4.0
background_padding = 18.0
shadow = false

[lockscreen_widgets.widget.lock_label]
type = "label"
output = "Virtual-1"
cx = 640.0
cy = 440.0
box_width = 440.0
box_height = 52.0
rotation = 0.0

[lockscreen_widgets.widget.lock_label.settings]
title = "PAPER"
description = "beige minimal editorial · press any key"
color = "#5c5548"
background = false
shadow = false
'''),
    ),
    "folio": dict(
        anim=dict(enabled=False),
        ui=dict(
            launcher_layout="simple", launcher_search="top", sidebar="none",
            panel=dict(transparency="soft", cc_placement="floating", cc_position="top-right",
                       launcher_placement="floating", launcher_position="center",
                       shadow=False, borders=True, border_color="primary", border_width=1.0),
            control_center=dict(width=460, show_shortcut_labels=False, hidden_tabs=["weather"]),
            clocks={
                "hero_time": dict(cx=1700.0, cy=990.0, box_width=380.0, box_height=130.0,
                                  format="%H:%M", color="#2b2823", background=False, shadow=False),
                "hero_date": dict(cx=1700.0, cy=1075.0, box_width=380.0, box_height=48.0,
                                  format="%A, %d %B", color="#6f7f6a", background=False, shadow=False),
            }),
        lock=dict(
            transition='[ "fade" ]', duration=0, tint_color="#f7f3ec",
            tint_intensity=0.50, blur_intensity=0.20,
            widgets='''[lockscreen_widgets.widget.lock_clock]
type = "clock"
output = "Virtual-1"
cx = 640.0
cy = 350.0
box_width = 420.0
box_height = 130.0
rotation = 0.0

[lockscreen_widgets.widget.lock_clock.settings]
clock_style = "digital"
format = "%H:%M"
color = "#2b2823"
background = false
shadow = false

[lockscreen_widgets.widget.lock_label]
type = "label"
output = "Virtual-1"
cx = 640.0
cy = 440.0
box_width = 440.0
box_height = 52.0
rotation = 0.0

[lockscreen_widgets.widget.lock_label.settings]
title = "FOLIO"
description = "minimal · no dock · press any key"
color = "#6f7f6a"
background = false
shadow = false
'''),
    ),
    "aubergine": dict(
        anim=dict(enabled=False),
        ui=dict(
            launcher_layout="full", launcher_search="top", sidebar="compact",
            panel=dict(transparency="solid", cc_placement="attached", cc_position="auto",
                       launcher_placement="floating", launcher_position="center",
                       shadow=True, borders=True, border_color="primary", border_width=1.0),
            control_center=dict(width=520, show_shortcut_labels=True, hidden_tabs=["weather"]),
            extra_bars={
                "side": dict(position="left", thickness=64, padding=0, spacing=0,
                             margin_ends=0, margin_edge=0, radius=0,
                             opacity=0.88, border="#77216f", border_width=0.0, shadow=False,
                             reserve_space=False, start=[], center=[], end=[]),
            },
            dock=dict(position="left", launcher_position="end",
                      pinned=["foot", "yazi", "thunar", "ladybird"],
                      icon_size=46, background_opacity=0.0, border="#77216f", border_width=0.0,
                      radius=0, margin_edge=0, margin_ends=0,
                      main_axis_padding=12, cross_axis_padding=8,
                      item_spacing=8, magnification=False, show_running=True, show_dots=True,
                      reserve_space=False, shadow=False, compositor_blur=False),
        ),
        lock=dict(
            transition='[ "fade" ]', duration=0, tint_color="#15101b",
            tint_intensity=0.55, blur_intensity=0.45,
            widgets='''[lockscreen_widgets.widget.lock_clock]
type = "clock"
output = "Virtual-1"
cx = 640.0
cy = 350.0
box_width = 420.0
box_height = 130.0
rotation = 0.0

[lockscreen_widgets.widget.lock_clock.settings]
clock_style = "digital"
format = "%H:%M"
color = "#e95420"
background = true
background_color = "#2c001e"
background_opacity = 0.80
background_radius = 18.0
background_padding = 18.0
shadow = true

[lockscreen_widgets.widget.lock_label]
type = "label"
output = "Virtual-1"
cx = 640.0
cy = 440.0
box_width = 440.0
box_height = 52.0
rotation = 0.0

[lockscreen_widgets.widget.lock_label.settings]
title = "AUBERGINE"
description = "ubuntu-style top panel + side dock · press any key"
color = "#fbe4f7"
background = false
shadow = true
'''),
    ),
    "luna": dict(
        anim=dict(enabled=False),
        ui=dict(
            launcher_layout="simple", launcher_search="top", sidebar="compact",
            panel=dict(transparency="solid", cc_placement="floating", cc_position="bottom-right",
                       launcher_placement="floating", launcher_position="center",
                       shadow=False, borders=True, border_color="primary", border_width=1.0),
            control_center=dict(width=460, show_shortcut_labels=False, hidden_tabs=["weather"]),
        ),
        lock=dict(
            transition='[ "fade" ]', duration=0, tint_color="#0d2460",
            tint_intensity=0.55, blur_intensity=0.25,
            widgets='''[lockscreen_widgets.widget.lock_clock]
type = "clock"
output = "Virtual-1"
cx = 640.0
cy = 350.0
box_width = 420.0
box_height = 130.0
rotation = 0.0

[lockscreen_widgets.widget.lock_clock.settings]
clock_style = "digital"
format = "%H:%M"
color = "#ffffff"
background = true
background_color = "#245edb"
background_opacity = 0.86
background_radius = 4.0
background_padding = 18.0
shadow = false

[lockscreen_widgets.widget.lock_label]
type = "label"
output = "Virtual-1"
cx = 640.0
cy = 440.0
box_width = 420.0
box_height = 52.0
rotation = 0.0

[lockscreen_widgets.widget.lock_label.settings]
title = "LUNA"
description = "windows xp style · blue taskbar · press any key"
color = "#d0dcff"
background = false
shadow = false
'''),
    ),
    "mica": dict(
        anim=dict(enabled=False),
        ui=dict(
            launcher_layout="full", launcher_search="top", sidebar="compact",
            panel=dict(transparency="glass", cc_placement="floating", cc_position="bottom-right",
                       launcher_placement="floating", launcher_position="center",
                       shadow=True, borders=True, border_color="primary", border_width=1.0),
            control_center=dict(width=480, show_shortcut_labels=False, hidden_tabs=["weather"]),
        ),
        lock=dict(
            transition='[ "fade" ]', duration=0, tint_color="#18181b",
            tint_intensity=0.55, blur_intensity=0.45,
            widgets='''[lockscreen_widgets.widget.lock_clock]
type = "clock"
output = "Virtual-1"
cx = 640.0
cy = 350.0
box_width = 420.0
box_height = 130.0
rotation = 0.0

[lockscreen_widgets.widget.lock_clock.settings]
clock_style = "digital"
format = "%H:%M"
color = "#50e6ff"
background = true
background_color = "#202020"
background_opacity = 0.80
background_radius = 22.0
background_padding = 18.0
shadow = true

[lockscreen_widgets.widget.lock_label]
type = "label"
output = "Virtual-1"
cx = 640.0
cy = 440.0
box_width = 420.0
box_height = 52.0
rotation = 0.0

[lockscreen_widgets.widget.lock_label.settings]
title = "MICA"
description = "windows 11 style · centered acrylic taskbar · press any key"
color = "#c9c9ce"
background = false
shadow = true
'''),
    ),
    "aqua": dict(
        anim=dict(enabled=False),
        ui=dict(
            launcher_layout="full", launcher_search="top", sidebar="compact",
            panel=dict(transparency="glass", cc_placement="floating", cc_position="top-right",
                       launcher_placement="floating", launcher_position="center",
                       shadow=True, borders=True, border_color="primary", border_width=1.0),
            control_center=dict(width=520, show_shortcut_labels=False, hidden_tabs=["weather"]),
            dock=dict(position="bottom", launcher_position="start",
                      pinned=["foot", "yazi", "thunar", "ladybird"],
                      icon_size=48, background_opacity=0.55, border="#ffffff", border_width=1.0,
                      radius=24, margin_edge=12, margin_ends=600,
                      main_axis_padding=16, cross_axis_padding=8,
                      item_spacing=8, magnification=True, show_running=True, show_dots=True,
                      reserve_space=True),
        ),
        lock=dict(
            transition='[ "fade" ]', duration=0, tint_color="#f5f5f7",
            tint_intensity=0.55, blur_intensity=0.55,
            widgets='''[lockscreen_widgets.widget.lock_clock]
type = "clock"
output = "Virtual-1"
cx = 640.0
cy = 350.0
box_width = 420.0
box_height = 130.0
rotation = 0.0

[lockscreen_widgets.widget.lock_clock.settings]
clock_style = "digital"
format = "%H:%M"
color = "#1d1d1f"
background = true
background_color = "#ffffff"
background_opacity = 0.72
background_radius = 22.0
background_padding = 18.0
shadow = false

[lockscreen_widgets.widget.lock_label]
type = "label"
output = "Virtual-1"
cx = 640.0
cy = 440.0
box_width = 420.0
box_height = 52.0
rotation = 0.0

[lockscreen_widgets.widget.lock_label.settings]
title = "AQUA"
description = "macOS style · menu bar + glass dock · press any key"
color = "#515154"
background = false
shadow = false
'''),
    ),

}

# Menu metadata for the drop-in theme switcher (order, description).
THEME_META = {
    "hacker": (10, "terminal green · ASCII rain · sharp"),
    "bw": (20, "stark monochrome · photo · analog clock"),
    "simple": (30, "calm light slate · soft corners"),
    "old-era": (40, "amber + magenta · gradient borders"),
    "aurora": (50, "arctic glass · bottom capsule bar · no motion"),
    "sakura": (60, "soft light bloom · left side rail · no motion"),
    "solstice": (70, "warm dune · right rail + dock · no motion"),
    "atelier": (80, "abstract colour study · floating pill bar · no motion"),
    "islands": (90, "floating islands · transparent bars · glass control center"),
    "folio": (100, "minimal editorial · no dock · pastel dune · no motion"),
    "aubergine": (110, "ubuntu-style top panel + side dock · aubergine/orange · no motion"),
    "paper": (120, "beige editorial · transparent bar · minimal dock"),
    "luna": (130, "windows xp style · blue taskbar · green hill · no motion"),
    "mica": (140, "windows 11 style · centered acrylic taskbar · blue nebula · no motion"),
    "aqua": (150, "macOS style · translucent menu bar + glass dock · no motion"),
}

# Only the hacker wallpaper is generated here. All other downloaded/internet
# wallpapers (bw/simple/old-era/aurora/sakura/solstice/atelier/islands/
# lagoon/paper/folio/aubergine/luna/mica/aqua) are kept untouched in their
# theme folders (see SOURCES.md).
WALLPAPERS = {
    "hacker": wall_hacker,
}


def build():
    THEMES.mkdir(parents=True, exist_ok=True)
    for name, base_t in THEME_DEFS.items():
        t = {**base_t, **EXTRA[name]}
        d = THEMES / name
        d.mkdir(parents=True, exist_ok=True)
        if name in WALLPAPERS:
            WALLPAPERS[name](d / "wallpaper.png")
        elif not (d / "wallpaper.png").exists():
            raise SystemExit(f"missing downloaded wallpaper for theme '{name}': {d / 'wallpaper.png'}")
        # merge palette/foot/yazi/starship dicts into one flat color dict
        colors = {}
        colors.update(t["foot"])
        colors.update(t["yazi"])
        colors.update(t["palette"])
        colors["name"] = name
        (d / "palette.json").write_text(json.dumps(palette_v2(t["palette_base"], colors), indent=2) + "\n")
        (d / "noctalia-settings.toml").write_text(noctalia_settings({**t, "bar": t["bar"]}).rstrip() + "\n")
        (d / "hyprland.lua").write_text(hyprland_lua({**t, "hypr": t["hypr"]}))
        (d / "foot.ini").write_text(foot_ini({**t, **t["foot"], "name": name}))
        (d / "starship.toml").write_text(t["starship"])
        (d / "yazi-theme.toml").write_text(yazi_theme_toml({**t["yazi"], "name": name}))
        (d / "mode").write_text(t["mode"] + "\n")
        order, desc = THEME_META.get(name, (100, "custom theme"))
        (d / "theme.conf").write_text(
            f"order={order}\ntitle={t['title']}\ndescription={desc}\naccent={t['palette']['primary']}\n"
        )
        gtk_dir = d / "gtk-3.0"
        gtk_dir.mkdir(exist_ok=True)
        animate = t.get("anim", {}).get("enabled", True)
        (gtk_dir / "settings.ini").write_text(gtk_settings_ini(name, t["mode"], animate=animate))
        (gtk_dir / "gtk.css").write_text(gtk_css(name, t["palette"]))
        print(f"built theme: {name} ({t['title']}) -> {d}")


if __name__ == "__main__":
    build()
