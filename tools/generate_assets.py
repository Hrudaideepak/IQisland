"""Generate the game's placeholder art and audio programmatically.

Every asset shipped under ``assets/`` is deterministic output of this script
so builds are reproducible. Replace individual files with real art as it
becomes available — the game code references files by path only.

Run from the repository root:

    python tools/generate_assets.py
"""

from __future__ import annotations

import math
from pathlib import Path

import numpy as np
import soundfile as sf
from PIL import Image, ImageDraw, ImageFilter, ImageFont

ROOT = Path(__file__).resolve().parent.parent
ASSETS = ROOT / "assets"
FONTS = ASSETS / "fonts"

SAND = (232, 210, 152)
SAND_DARK = (214, 188, 128)
JUNGLE = (46, 120, 50)
JUNGLE_DARK = (34, 95, 40)
STONE = (140, 140, 145)
WOOD = (150, 105, 60)
WATER = (48, 110, 180)
SKY = (135, 200, 235)

FONT_BOLD = str(FONTS / "DejaVuSans-Bold.ttf")
FONT_REG = str(FONTS / "DejaVuSans.ttf")


def font(size: int, bold: bool = False) -> ImageFont.FreeTypeFont:
    return ImageFont.truetype(FONT_BOLD if bold else FONT_REG, size)


def save(img: Image.Image, rel: str) -> None:
    path = ASSETS / rel
    path.parent.mkdir(parents=True, exist_ok=True)
    img.save(path)
    print(f"  {rel}  {img.size[0]}x{img.size[1]}")


# ---------------------------------------------------------------------------
# Image assets
# ---------------------------------------------------------------------------

def make_button(name: str, base: tuple[int, int, int], size=(256, 72)) -> None:
    img = Image.new("RGBA", size, (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    w, h = size
    darker = tuple(max(0, c - 40) for c in base)
    lighter = tuple(min(255, c + 35) for c in base)
    d.rounded_rectangle([0, 0, w - 1, h - 1], radius=14, fill=darker)
    d.rounded_rectangle([3, 3, w - 4, h - 4 * 2], radius=12, fill=base)
    d.line([(10, 6), (w - 10, 6)], fill=lighter, width=3)
    save(img, name)


def make_icon(name: str, bg: tuple[int, int, int], glyph: str, fg=(255, 255, 255)) -> None:
    size = 96
    img = Image.new("RGBA", (size, size), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    d.ellipse([4, 4, size - 4, size - 4], fill=bg)
    d.ellipse([8, 8, size - 8, size - 8], outline=tuple(min(255, c + 50) for c in bg), width=3)
    f = font(48, bold=True)
    bbox = d.textbbox((0, 0), glyph, font=f)
    d.text(
        ((size - (bbox[2] - bbox[0])) / 2 - bbox[0], (size - (bbox[3] - bbox[1])) / 2 - bbox[1]),
        glyph, font=f, fill=fg,
    )
    save(img, name)


def make_beach_tile() -> None:
    size = 256
    img = Image.new("RGB", (size, size), SAND)
    d = ImageDraw.Draw(img)
    rng = np.random.default_rng(7)
    for _ in range(160):
        x, y = rng.integers(0, size, 2)
        d.point((int(x), int(y)), fill=SAND_DARK)
    # gentle water edge at the top
    for y in range(64):
        alpha = int(160 * (1 - y / 64))
        overlay = Image.new("RGBA", (size, 1), WATER + (alpha,))
        img.paste(Image.alpha_composite(img.crop((0, y, size, y + 1)).convert("RGBA"), overlay).convert("RGB"), (0, y))
    save(img, "images/environment/beach_tile.png")


def make_jungle_tile() -> None:
    size = 256
    img = Image.new("RGB", (size, size), JUNGLE)
    d = ImageDraw.Draw(img)
    rng = np.random.default_rng(11)
    for _ in range(220):
        x, y = (int(v) for v in rng.integers(0, size, 2))
        r = int(rng.integers(3, 9))
        d.ellipse([x - r, y - r // 2, x + r, y + r // 2], fill=JUNGLE_DARK)
    save(img, "images/environment/jungle_tile.png")


def make_campfire() -> None:
    size = 128
    img = Image.new("RGBA", (size, size), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    # logs
    d.line([(28, 104), (100, 84)], fill=WOOD, width=12)
    d.line([(28, 84), (100, 104)], fill=WOOD, width=12)
    # flame: layered teardrops
    for bbox, color in (
        ([44, 28, 84, 96], (230, 80, 20, 255)),
        ([50, 44, 78, 96], (245, 150, 30, 255)),
        ([56, 58, 72, 96], (250, 220, 90, 255)),
    ):
        cx = (bbox[0] + bbox[2]) // 2
        d.polygon([(bbox[0], bbox[3]), (cx, bbox[1]), (bbox[2], bbox[3])], fill=color)
        d.ellipse(bbox, fill=color)
    save(img, "images/environment/campfire.png")


def make_cave() -> None:
    size = 256
    img = Image.new("RGBA", (size, size), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    d.pieslice([16, 40, 240, 280], 180, 360, fill=(90, 85, 80, 255))
    d.pieslice([80, 110, 176, 250], 180, 360, fill=(25, 22, 20, 255))
    save(img, "images/environment/cave_entrance.png")


def make_fog() -> None:
    size = 256
    img = Image.new("RGBA", (size, size), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    for bbox in ([10, 90, 120, 160], [70, 60, 200, 140], [130, 100, 246, 170]):
        d.ellipse(bbox, fill=(225, 230, 235, 110))
    save(img.filter(ImageFilter.GaussianBlur(6)), "images/environment/fog_cloud.png")


def make_shelter(level: int, name: str) -> None:
    size = 256
    img = Image.new("RGBA", (size, size), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    if level == 1:
        d.polygon([(40, 200), (128, 80), (216, 200)], outline=WOOD, width=16)
        d.line([(128, 80), (128, 200)], fill=WOOD, width=10)
        d.line([(40, 200), (216, 200)], fill=WOOD, width=12)
    else:
        d.rectangle([56, 120, 200, 208], fill=STONE, outline=(100, 100, 105), width=6)
        d.polygon([(44, 120), (128, 56), (212, 120)], fill=(120, 80, 45))
        d.rectangle([112, 152, 144, 208], fill=(70, 50, 30))
    save(img, name)


def make_player(name: str, leg_phase: int = 0) -> None:
    size = 96
    img = Image.new("RGBA", (size, size), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    skin, shirt, pants = (232, 190, 150), (70, 110, 170), (80, 70, 60)
    d.ellipse([36, 8, 60, 32], fill=skin)                       # head
    d.rounded_rectangle([34, 34, 62, 62], radius=6, fill=shirt)  # torso
    d.line([(36, 40), (26, 58)], fill=skin, width=7)             # arms
    d.line([(60, 40), (70, 58 - leg_phase * 4)], fill=skin, width=7)
    d.line([(41, 62), (38, 88)], fill=pants, width=9)            # legs
    d.line([(55, 62), (58 + leg_phase * 6, 88)], fill=pants, width=9)
    save(img, name)


def make_creature_shadow() -> None:
    size = 128
    img = Image.new("RGBA", (size, size), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    d.ellipse([16, 40, 112, 104], fill=(30, 25, 40, 220))
    d.polygon([(32, 44), (44, 22), (56, 44)], fill=(30, 25, 40, 220))
    d.polygon([(72, 44), (84, 22), (96, 44)], fill=(30, 25, 40, 220))
    for ex in (44, 84):
        d.ellipse([ex - 6, 58, ex + 6, 70], fill=(255, 60, 60, 255))
    save(img.filter(ImageFilter.GaussianBlur(1)), "images/characters/creature_shadow.png")


def make_logic_textures() -> None:
    cell = Image.new("RGBA", (96, 96), (0, 0, 0, 0))
    d = ImageDraw.Draw(cell)
    d.rounded_rectangle([2, 2, 94, 94], radius=10, fill=(240, 238, 230), outline=(170, 165, 150), width=3)
    save(cell, "images/puzzles/logic/grid_cell.png")

    hl = Image.new("RGBA", (96, 96), (0, 0, 0, 0))
    d = ImageDraw.Draw(hl)
    d.rounded_rectangle([2, 2, 94, 94], radius=10, fill=(90, 160, 230, 255), outline=(40, 100, 180), width=3)
    save(hl, "images/puzzles/logic/grid_highlight.png")

    marker = Image.new("RGBA", (64, 64), (0, 0, 0, 0))
    d = ImageDraw.Draw(marker)
    d.ellipse([6, 6, 58, 58], fill=(60, 56, 50))
    f = font(30, bold=True)
    bbox = d.textbbox((0, 0), "3", font=f)
    d.text(((64 - bbox[2] + bbox[0]) / 2, (64 - bbox[3] + bbox[1]) / 2), "3", font=f, fill=(255, 245, 220))
    save(marker, "images/puzzles/logic/number_marker.png")


def make_card_back() -> None:
    img = Image.new("RGBA", (128, 176), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    d.rounded_rectangle([2, 2, 126, 174], radius=14, fill=(38, 70, 120), outline=(220, 200, 130), width=4)
    for i in range(3):
        cx, cy = 64, 40 + i * 48
        d.polygon([(cx, cy - 12), (cx + 10, cy), (cx, cy + 12), (cx - 10, cy)], outline=(220, 200, 130), width=2)
    save(img, "images/puzzles/memory/card_back.png")


def make_pipes() -> None:
    """Straight pipe connects top<->bottom; corner connects top<->right."""
    for name, kind in (("pipe_straight", "straight"), ("pipe_corner", "corner")):
        img = Image.new("RGBA", (96, 96), (30, 60, 90, 255))
        d = ImageDraw.Draw(img)
        pipe, rim = (170, 180, 190), (120, 130, 140)
        if kind == "straight":
            d.rectangle([36, 0, 60, 96], fill=pipe, outline=rim, width=3)
        else:
            d.rectangle([36, 0, 96, 60], fill=pipe, outline=rim, width=3)
            d.rectangle([36, 36, 60, 60], fill=pipe)  # seamless elbow joint
        save(img, f"images/puzzles/spatial/{name}.png")


def make_tangram(idx: int, color: tuple[int, int, int]) -> None:
    img = Image.new("RGBA", (128, 128), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    d.polygon([(10, 10), (118, 10), (64, 118)], fill=color, outline=(30, 30, 30))
    save(img, f"images/puzzles/spatial/tangram_piece_{idx}.png")


def make_parchment() -> None:
    size = (512, 256)
    img = Image.new("RGB", size, (235, 216, 170))
    d = ImageDraw.Draw(img)
    rng = np.random.default_rng(3)
    for _ in range(400):
        x = int(rng.integers(0, size[0]))
        y = int(rng.integers(0, size[1]))
        d.point((x, y), fill=(220, 200, 155))
    d.rounded_rectangle([6, 6, size[0] - 7, size[1] - 7], radius=18, outline=(150, 115, 70), width=5)
    save(img, "images/puzzles/word/parchment_bg.png")


def make_panel() -> None:
    img = Image.new("RGBA", (320, 320), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    d.rounded_rectangle([2, 2, 318, 318], radius=20, fill=(42, 46, 56, 225),
                        outline=(120, 126, 140), width=3)
    save(img, "images/ui/panel_background.png")


def make_logo() -> None:
    size = (512, 512)
    img = Image.new("RGBA", size, (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    d.ellipse([56, 56, 456, 456], fill=JUNGLE, outline=(220, 200, 130), width=10)
    d.polygon([(256, 120), (356, 300), (156, 300)], fill=SAND)  # island silhouette
    d.pieslice([196, 200, 316, 330], 180, 360, fill=WATER)
    f = font(96, bold=True)
    txt = "IQ"
    bbox = d.textbbox((0, 0), txt, font=f)
    d.text(((512 - bbox[2]) / 2, 300), txt, font=f, fill=(255, 245, 220))
    f2 = font(44, bold=True)
    t2 = "ISLAND"
    bbox2 = d.textbbox((0, 0), t2, font=f2)
    d.text(((512 - bbox2[2]) / 2, 400), t2, font=f2, fill=(255, 245, 220))
    save(img, "images/ui/logo.png")


def generate_images() -> None:
    print("Images:")
    make_button("images/ui/button_primary.png", (62, 130, 200))
    make_button("images/ui/button_secondary.png", (120, 124, 134))
    make_beach_tile()
    make_jungle_tile()
    make_campfire()
    make_cave()
    make_fog()
    make_shelter(1, "images/environment/shelter_lv1.png")
    make_shelter(2, "images/environment/shelter_lv2.png")
    make_player("images/characters/player_idle.png", leg_phase=0)
    make_player("images/characters/player_walk.png", leg_phase=1)
    make_creature_shadow()
    make_logic_textures()
    make_card_back()
    make_pipes()
    make_tangram(1, (210, 90, 80))
    make_tangram(2, (90, 150, 210))
    make_parchment()
    make_panel()
    make_logo()
    make_icon("images/ui/icon_hunger.png", (200, 120, 40), "H")
    make_icon("images/ui/icon_energy.png", (90, 160, 80), "E")
    make_icon("images/ui/icon_sanity.png", (130, 90, 180), "S")
    make_icon("images/ui/icon_wood.png", (150, 105, 60), "W")
    make_icon("images/ui/icon_stone.png", (130, 130, 135), "T")
    make_icon("images/ui/icon_cloth.png", (200, 170, 120), "C")


# ---------------------------------------------------------------------------
# Audio assets (synthesised OGG)
# ---------------------------------------------------------------------------

SAMPLE_RATE = 44100


def tone(freq: float, seconds: float, decay: float = 3.0, harmonics=(1.0, 0.3, 0.12)) -> np.ndarray:
    t = np.linspace(0, seconds, int(SAMPLE_RATE * seconds), endpoint=False)
    wave = sum(a * np.sin(2 * np.pi * freq * (i + 1) * t) for i, a in enumerate(harmonics))
    env = np.exp(-decay * t)
    return (wave * env / max(1e-9, np.max(np.abs(wave * env))) * 0.8).astype(np.float32)


def pad(chords: list[list[float]], seconds_per: float) -> np.ndarray:
    out = []
    t = np.linspace(0, seconds_per, int(SAMPLE_RATE * seconds_per), endpoint=False)
    fade = np.minimum(1, np.minimum(t / 0.4, (seconds_per - t) / 0.4).clip(0, 1))
    for chord in chords:
        wave = sum(np.sin(2 * np.pi * f * t) + 0.4 * np.sin(2 * np.pi * f * 2 * t) for f in chord)
        out.append(wave * fade / (len(chord) * 1.4))
    return (np.concatenate(out) * 0.5).astype(np.float32)


def save_ogg(data: np.ndarray, rel: str) -> None:
    path = ASSETS / rel
    path.parent.mkdir(parents=True, exist_ok=True)
    sf.write(path, data, SAMPLE_RATE, format="OGG", subtype="VORBIS")
    print(f"  {rel}  ({len(data) / SAMPLE_RATE:.1f}s)")


def generate_audio() -> None:
    print("Audio:")
    # UI + short effects
    save_ogg(tone(880, 0.08, 18), "sounds/sfx/ui_click.ogg")
    save_ogg(tone(660, 0.25, 8), "sounds/sfx/item_collect.ogg")
    save_ogg(np.concatenate([tone(392, 0.2, 10), tone(262, 0.5, 6)]), "sounds/sfx/puzzle_fail.ogg")
    save_ogg(np.concatenate([tone(523, 0.12, 14), tone(659, 0.12, 14), tone(784, 0.3, 8)]),
             "sounds/sfx/shelter_upgrade.ogg")
    save_ogg(np.concatenate([tone(440, 0.3, 5), tone(415, 0.3, 5), tone(440, 0.4, 5)]),
             "sounds/sfx/storm_warning.ogg")
    save_ogg(np.concatenate([tone(523, 0.15, 12), tone(659, 0.15, 12), tone(784, 0.4, 6)]),
             "sounds/music/puzzle_success.ogg")
    # Ambient loops (kept short; Kivy can loop them)
    save_ogg(pad([[262, 330, 392], [294, 370, 440]], 4.0), "sounds/music/day_theme.ogg")
    save_ogg(pad([[220, 262, 330], [196, 247, 294]], 4.5), "sounds/music/night_theme.ogg")
    save_ogg(pad([[110, 131, 165], [104, 124, 156]], 5.0), "sounds/music/low_sanity_layer.ogg")


if __name__ == "__main__":
    generate_images()
    generate_audio()
    print("Done.")
