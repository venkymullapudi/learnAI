"""Draws the animated diagrams used by the lessons. Needs Pillow: pip install pillow

    python animate.py            draw every animation
    python animate.py 07 kv      draw only these
"""
import json
import pathlib
import sys
from concurrent.futures import ProcessPoolExecutor

from PIL import Image, ImageColor

from animations.draw import DARK, H, LIGHT, W, Canvas
from animations.scenes import SCENES

ROOT = pathlib.Path(__file__).parent
OUT = ROOT / "content/gifs"
MS = 80


def frames(name, theme):
    title, steps, draw = SCENES[name]
    for k, (caption, seconds) in enumerate(steps):
        count = round(seconds * 1000 / MS)
        for i in range(count):
            c = Canvas(theme)
            draw(c, k, i / (count - 1))
            c.frame(title, caption, k, len(steps))
            yield c.im.resize((W, H), Image.LANCZOS)


def render(job):
    name, suffix, theme = job
    shots = list(frames(name, theme))
    # One palette for the whole animation keeps unchanged areas identical, so only changes are stored.
    pick = shots[::max(1, len(shots) // 24)] + [shots[-1]]
    sheet = Image.new("RGB", (W, H * len(pick)))
    for i, im in enumerate(pick):
        sheet.paste(im, (0, i * H))
    mixed = sheet.quantize(80, Image.Quantize.MEDIANCUT, dither=Image.Dither.NONE).getpalette()[:240]
    exact = [v for colour in dict.fromkeys(theme.values()) for v in ImageColor.getrgb(colour)]
    palette = Image.new("P", (1, 1))
    palette.putpalette(exact + mixed)
    flat = [im.quantize(palette=palette, dither=Image.Dither.NONE) for im in shots]
    flat[0].save(OUT / f"{name}{suffix}.gif", save_all=True, append_images=flat[1:], duration=MS, loop=0, optimize=False)
    flat[-1].save(OUT / f"{name}{suffix}.png", optimize=True)
    return name + suffix, (OUT / f"{name}{suffix}.gif").stat().st_size // 1024


if __name__ == "__main__":
    OUT.mkdir(exist_ok=True)
    wanted = sys.argv[1:] or list(SCENES)
    jobs = [(n, s, t) for n in wanted for s, t in (("", LIGHT), ("-dark", DARK))]
    with ProcessPoolExecutor(4) as pool:
        for name, kb in pool.map(render, jobs):
            print(f"{name:12} {kb} KB")
    info = {n: {"title": t, "steps": [s for s, _ in steps]} for n, (t, steps, _) in SCENES.items()}
    (OUT / "scenes.json").write_text(json.dumps(info, indent=1) + "\n")
