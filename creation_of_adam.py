"""
Creation of Adam, drawn with thousands of colored letters and digits.

Every cell of the painting is replaced by a random character in a random font,
tinted with the color of the original pixel. Dark areas get sparse symbols,
bright areas get dense ones. The picture fades in from black, gently shimmers,
and fades out the same way.
"""
import argparse
import random
import sys
from pathlib import Path

import pygame

DEFAULT_IMAGE = Path(__file__).parent / "assets" / "creation_of_adam.jpg"

# symbols from sparse (dark) to dense (bright)
BUCKETS = [
    ". ,", "':`;-", "il1I!", "tfjr7/", "xnuvc23",
    "eaosz5S", "KXYZ49E", "MWB8&R", "@#%0QDGO",
]
FONT_NAMES = [
    "consolas", "couriernew", "dejavusansmono", "timesnewroman", "georgia",
    "arial", "impact", "comicsansms", "palatinolinotype", "verdana", "trebuchetms",
]


def ease(t):
    t = max(0.0, min(1.0, t))
    return t * t * (3 - 2 * t)


def parse_args():
    p = argparse.ArgumentParser(description="Painting made of colored letters and digits.")
    p.add_argument("--image", type=Path, default=DEFAULT_IMAGE, help="path to the image")
    p.add_argument("--cell", type=int, nargs=2, metavar=("W", "H"), default=(5, 7),
                   help="cell size in pixels; smaller = more symbols (default: 5 7)")
    p.add_argument("--fade-in", type=float, default=5.0, help="fade-in seconds")
    p.add_argument("--hold", type=float, default=8.0, help="full picture seconds")
    p.add_argument("--fade-out", type=float, default=5.0, help="fade-out seconds")
    p.add_argument("--shimmer", type=int, default=900, help="symbols flickering per frame")
    p.add_argument("--glow", type=int, default=110, help="glow strength 0-255")
    p.add_argument("--underlay", type=int, default=28, help="dim picture under symbols 0-255")
    p.add_argument("--windowed", action="store_true", help="run in a window instead of fullscreen")
    p.add_argument("--loop", action="store_true", help="repeat forever")
    p.add_argument("--fps", type=int, default=60)
    return p.parse_args()


def main():
    a = parse_args()
    CW, CH = a.cell

    pygame.init()
    try:
        src = pygame.image.load(str(a.image))
    except Exception as e:
        sys.exit(f"Cannot load image '{a.image}': {e}")
    iw, ih = src.get_size()

    if a.windowed:
        info = pygame.display.Info()
        SW, SH = int(info.current_w * 0.9), int(info.current_h * 0.9)
        screen = pygame.display.set_mode((SW, SH))
    else:
        SW, SH = pygame.display.get_desktop_sizes()[0]
        screen = pygame.display.set_mode((SW, SH), pygame.FULLSCREEN)
        pygame.mouse.set_visible(False)
    pygame.display.set_caption("Creation of Adam")
    clock = pygame.time.Clock()

    # fit the painting into the screen keeping proportions
    scale = min(SW / iw, SH / ih)
    COLS, ROWS = int(iw * scale) // CW, int(ih * scale) // CH
    W, H = COLS * CW, ROWS * CH
    OX, OY = (SW - W) // 2, (SH - H) // 2

    # fonts
    fonts = [pygame.font.SysFont(n, int(CH * 0.95), bold=random.random() < 0.4)
             for n in FONT_NAMES if pygame.font.match_font(n)]
    if not fonts:
        fonts = [pygame.font.Font(None, int(CH * 1.3))]

    white = {}

    def tinted(fi, ch, color, k=1.0):
        key = (fi, ch)
        if key not in white:
            white[key] = fonts[fi].render(ch, True, (255, 255, 255)).convert_alpha()
        s = white[key].copy()
        s.fill(tuple(min(255, int(c * k)) for c in color), special_flags=pygame.BLEND_RGB_MULT)
        return s

    # dim underlay so gaps between symbols are not pitch black
    under = pygame.transform.smoothscale(src, (W, H)).convert()
    under.fill((a.underlay,) * 3, special_flags=pygame.BLEND_RGB_MULT)

    small = pygame.transform.smoothscale(src, (COLS, ROWS))
    canvas = under.copy()
    cells = []

    for cy in range(ROWS):
        for cx in range(COLS):
            r, g, b = small.get_at((cx, cy))[:3]
            lum = 0.299 * r + 0.587 * g + 0.114 * b
            r, g, b = (lum + (c - lum) * 1.35 for c in (r, g, b))   # boost saturation
            m = max(r, g, b, 1)
            if m < 90:                                              # lift dark colors
                k = 90 / m
                r, g, b = r * k, g * k, b * k
            color = tuple(max(0, min(255, int(v))) for v in (r, g, b))

            level = min(int(((lum / 255) ** 0.8) * len(BUCKETS)), len(BUCKETS) - 1)
            ch = random.choice(BUCKETS[level])
            if ch == " ":
                ch = "."
            fi = random.randrange(len(fonts))
            surf = tinted(fi, ch, color)
            gw, gh = surf.get_size()
            pos = (cx * CW + (CW - gw) // 2, cy * CH + (CH - gh) // 2)
            canvas.blit(surf, pos)
            cells.append((fi, ch, color, pygame.Rect(cx * CW, cy * CH, CW, CH), pos))

    n = len(cells)
    fade_surf = pygame.Surface((W, H))
    fade_surf.fill((0, 0, 0))
    view = pygame.Surface((W, H)).convert()

    t_out0 = a.fade_in + a.hold
    total = t_out0 + a.fade_out
    start = pygame.time.get_ticks() / 1000

    while True:
        for e in pygame.event.get():
            if e.type == pygame.QUIT or (e.type == pygame.KEYDOWN and e.key == pygame.K_ESCAPE):
                pygame.quit()
                return
            if e.type == pygame.KEYDOWN and e.key == pygame.K_r:
                start = pygame.time.get_ticks() / 1000

        t = pygame.time.get_ticks() / 1000 - start

        # quiet shimmer
        for _ in range(a.shimmer):
            fi, ch, color, rect, pos = cells[random.randrange(n)]
            canvas.blit(under, rect, rect)
            canvas.blit(tinted(fi, ch, color, random.uniform(0.7, 1.12)), pos)

        # glow
        view.blit(canvas, (0, 0))
        tiny = pygame.transform.smoothscale(canvas, (max(1, W // 8), max(1, H // 8)))
        glow = pygame.transform.smoothscale(tiny, (W, H))
        glow.fill((a.glow,) * 3, special_flags=pygame.BLEND_RGB_MULT)
        view.blit(glow, (0, 0), special_flags=pygame.BLEND_RGB_ADD)

        # fade in / out with the same easing
        if t < a.fade_in:
            dark = 1.0 - ease(t / a.fade_in)
        elif t < t_out0:
            dark = 0.0
        else:
            dark = ease((t - t_out0) / a.fade_out)
        if dark > 0:
            fade_surf.set_alpha(int(255 * dark))
            view.blit(fade_surf, (0, 0))

        screen.fill((0, 0, 0))
        screen.blit(view, (OX, OY))
        pygame.display.flip()
        clock.tick(a.fps)

        if t > total + 1:
            if a.loop:
                start = pygame.time.get_ticks() / 1000
            else:
                pygame.quit()
                return


if __name__ == "__main__":
    main()
