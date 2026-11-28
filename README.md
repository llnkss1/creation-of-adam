<div align="center">

# 🎨 Creation of Adam — ASCII

**Michelangelo's fresco rebuilt from thousands of colored letters and digits in different fonts.**

![Python](https://img.shields.io/badge/python-3.8%2B-blue?logo=python&logoColor=white)
![pygame](https://img.shields.io/badge/pygame-2.5%2B-green)
![License](https://img.shields.io/badge/license-MIT-lightgrey)

</div>

The painting fades in out of the dark, every pixel replaced by a symbol: dark areas get sparse
characters (`. ,  ' :`), bright areas get dense ones (`@ # % 8 &`). Each symbol has its own font
and is tinted with the original color. The picture softly shimmers, glows, and fades out the same way
it appeared.

## Quick start

```bash
git clone https://github.com/<your-name>/creation-of-adam-ascii.git
cd creation-of-adam-ascii
pip install -r requirements.txt
python creation_of_adam.py
```

`Esc` — exit, `R` — restart.

## Options

| Flag | Default | Description |
|---|---|---|
| `--image PATH` | `assets/creation_of_adam.jpg` | any image you like |
| `--cell W H` | `5 7` | symbol size in px; smaller = more symbols, more detail |
| `--fade-in S` | `5` | fade-in duration, seconds |
| `--hold S` | `8` | how long the full picture stays |
| `--fade-out S` | `5` | fade-out duration, seconds |
| `--shimmer N` | `900` | symbols flickering per frame (lower if it lags) |
| `--glow N` | `110` | glow strength, 0–255 |
| `--underlay N` | `28` | brightness of the dim picture behind symbols, 0–255 |
| `--windowed` | off | run in a window instead of fullscreen |
| `--loop` | off | repeat forever |
| `--fps N` | `60` | frame rate |

Examples:

```bash
python creation_of_adam.py --windowed --cell 8 11     # lighter, for slow machines
python creation_of_adam.py --cell 4 6 --loop          # ultra detailed, endless
python creation_of_adam.py --image my_photo.jpg       # your own picture
```

## How it works

1. The image is downscaled to a grid of `COLS × ROWS` cells.
2. For each cell the luminance picks a symbol set, a random font and character are chosen,
   and the glyph is tinted with the cell's color (saturation boosted, dark tones lifted).
3. Every frame a random batch of cells is redrawn with slightly different brightness — the shimmer.
4. A blurred copy of the frame is added on top for the glow.
5. A black overlay with smoothstep easing handles both the appearance and the disappearance.

## Notes

- Fonts are picked from those installed on your system; missing ones are skipped.
- *The Creation of Adam* (c. 1512) by Michelangelo is in the public domain.

## License

MIT — see [LICENSE](LICENSE).

---

<div align="center">

### 🇷🇺 По-русски

Картина «Сотворение Адама» собирается из тысяч цветных букв и цифр разных шрифтов.
Тёмные участки — редкие символы, светлые — плотные. Картина плавно появляется из темноты,
переливается и так же плавно исчезает.

</div>

```bash
pip install -r requirements.txt
python creation_of_adam.py
```

Если тормозит — `--shimmer 300` или `--cell 8 11`. Окно вместо полного экрана — `--windowed`.
