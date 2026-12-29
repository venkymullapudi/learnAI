"""Small drawing kit for the animated diagrams. Coordinates are in a 640 x 400 canvas."""
import math
import pathlib

from PIL import Image, ImageDraw, ImageFont

W, H, SS = 640, 400, 2
LIGHT = dict(bg="#ffffff", ink="#15242a", soft="#56696f", line="#c3d0d3", tint="#dcecee", accent="#0b6470",
             warm="#d9622b", sun="#f4bd4f", good="#2f8a55", bad="#c23b32", on="#ffffff", skin="#f3c9a5", dark="#15242a")
DARK = dict(bg="#172327", ink="#e3ebec", soft="#a7b7bc", line="#42555b", tint="#22434a", accent="#6fc7d3",
            warm="#f09a68", sun="#f4bd4f", good="#74cf98", bad="#f08a80", on="#10191c", skin="#e8b88f", dark="#10191c")
FONTS = ["/System/Library/Fonts/Supplemental/Arial Rounded Bold.ttf", "DejaVuSans-Bold.ttf"]
_fonts = {}


def font(size):
    if size not in _fonts:
        for name in FONTS:
            try:
                _fonts[size] = ImageFont.truetype(name, size * SS)
                break
            except OSError:
                pass
        else:
            _fonts[size] = ImageFont.load_default(size * SS)
    return _fonts[size]


def lerp(a, b, t):
    return a + (b - a) * t


def seg(p, a=0.0, b=0.6):
    """Eased progress of p through the window a..b."""
    t = min(1, max(0, (p - a) / (b - a)))
    return t * t * (3 - 2 * t)


class Canvas:
    def __init__(self, theme):
        self.t = theme
        self.im = Image.new("RGB", (W * SS, H * SS), theme["bg"])
        self.d = ImageDraw.Draw(self.im)

    def c(self, name):
        return self.t.get(name, name) if name else None

    def box(self, x, y, w, h, fill="tint", line=None, r=10, lw=2):
        if w <= 0 or h <= 0:
            return
        r = min(r, w / 2, h / 2)
        self.d.rounded_rectangle([x * SS, y * SS, (x + w) * SS, (y + h) * SS], r * SS, self.c(fill), self.c(line), lw * SS)

    def dot(self, x, y, r, fill="accent", line=None, lw=2):
        self.d.ellipse([(x - r) * SS, (y - r) * SS, (x + r) * SS, (y + r) * SS], self.c(fill), self.c(line), lw * SS)

    def line(self, pts, color="line", lw=3):
        self.d.line([(x * SS, y * SS) for x, y in pts], self.c(color), round(lw * SS), joint="curve")
        for x, y in (pts[0], pts[-1]):
            self.dot(x, y, lw / 2, color)

    def dash(self, x1, y1, x2, y2, color="line", lw=3, gap=12):
        n = max(1, int(math.dist((x1, y1), (x2, y2)) / gap))
        for i in range(0, n, 2):
            a, b = i / n, min(1, (i + 1) / n)
            self.line([(lerp(x1, x2, a), lerp(y1, y2, a)), (lerp(x1, x2, b), lerp(y1, y2, b))], color, lw)

    def poly(self, pts, fill="accent"):
        self.d.polygon([(x * SS, y * SS) for x, y in pts], self.c(fill))

    def arrow(self, x1, y1, x2, y2, color="soft", lw=3, head=10):
        a = math.atan2(y2 - y1, x2 - x1)
        bx, by = x2 - head * math.cos(a), y2 - head * math.sin(a)
        self.line([(x1, y1), (bx, by)], color, lw)
        s = head * .65
        self.poly([(x2, y2), (bx - s * math.sin(a), by + s * math.cos(a)), (bx + s * math.sin(a), by - s * math.cos(a))], color)

    def text(self, x, y, s, size=20, color="ink", anchor="mm", fit=None):
        width = self.d.textlength(s, font(size)) / SS
        assert fit is None or width <= fit, f"text too wide ({width:.0f} > {fit}): {s}"
        left = x - {"l": 0, "m": width / 2, "r": width}[anchor[0]]
        assert left >= 2 and left + width <= W - 2, f"text leaves the canvas: {s}"
        self.d.text((x * SS, y * SS), s, self.c(color), font(size), anchor)

    def card(self, x, y, w, h, s="", fill="tint", color="ink", size=20, line=None, r=10):
        """A labelled box centred on x, y. Lines are separated by a newline."""
        self.box(x - w / 2, y - h / 2, w, h, fill, line, r)
        rows = s.split("\n")
        for i, row in enumerate(rows):
            self.text(x, y + (i - (len(rows) - 1) / 2) * size * 1.2, row, size, color, fit=w - 6)

    def bubble(self, x, y, w, h, s, tail, size=20, fill="tint", color="ink"):
        tx, ty = tail
        bx = min(max(tx, x - w / 2 + 24), x + w / 2 - 24)
        edge = y + h / 2 - 2 if ty > y else y - h / 2 + 2
        self.poly([(bx - 10, edge), (bx + 10, edge), (tx, ty)], fill)
        self.card(x, y, w, h, s, fill, color, size, r=16)

    def tick(self, x, y, s=12, color="good"):
        self.line([(x - s, y), (x - s * .25, y + s * .7), (x + s, y - s * .75)], color, s * .38)

    def cross(self, x, y, s=10, color="bad"):
        self.line([(x - s, y - s), (x + s, y + s)], color, s * .42)
        self.line([(x - s, y + s), (x + s, y - s)], color, s * .42)

    def face(self, x, y, s, mood, color="dark"):
        for dx in (-.32, .32):
            self.dot(x + dx * s, y - .08 * s, .09 * s, color)
        box = [(x - .3 * s) * SS, (y - .05 * s) * SS, (x + .3 * s) * SS, (y + .42 * s) * SS]
        if mood == "happy":
            self.d.arc(box, 25, 155, self.c(color), round(.09 * s * SS))
        elif mood == "sad":
            self.d.arc([box[0], box[1] + .28 * s * SS, box[2], box[3] + .28 * s * SS], 205, 335, self.c(color), round(.09 * s * SS))
        elif mood == "oh":
            self.dot(x, y + .3 * s, .13 * s, color)
        else:
            self.line([(x - .2 * s, y + .3 * s), (x + .2 * s, y + .3 * s)], color, .08 * s)

    def person(self, x, y, s=26, shirt="warm", mood="happy"):
        """Head centred on x, y with radius about s."""
        self.d.pieslice([(x - 1.25 * s) * SS, (y + .75 * s) * SS, (x + 1.25 * s) * SS, (y + 3.1 * s) * SS], 180, 360, self.c(shirt))
        self.dot(x, y, s, "skin")
        self.face(x, y, s, mood)

    def robot(self, x, y, s=26, body="accent", mood="happy"):
        self.line([(x, y - .8 * s), (x, y - 1.35 * s)], "soft", 3)
        self.dot(x, y - 1.4 * s, .17 * s, "warm")
        self.box(x - .75 * s, y + 1.0 * s, 1.5 * s, .92 * s, body, r=.25 * s)
        self.box(x - s, y - .82 * s, 2 * s, 1.64 * s, body, r=.4 * s)
        self.box(x - .78 * s, y - .6 * s, 1.56 * s, 1.2 * s, "#eaf6f7", r=.3 * s)
        self.face(x, y, s, mood)

    def pizza(self, x, y, r=22):
        self.dot(x, y, r, "#c98338")
        self.dot(x, y, r * .82, "sun")
        for a in (.4, 1.9, 3.3, 4.8):
            self.dot(x + math.cos(a) * r * .45, y + math.sin(a) * r * .45, r * .17, "#c23b32")

    def plate(self, x, y, r=16, fill="#eaf6f7"):
        self.dot(x, y, r, fill, "accent", 2)
        self.dot(x, y, r * .55, fill, "line", 1)

    def page(self, x, y, w=44, h=56, fill="tint", line="accent", n=4):
        self.box(x - w / 2, y - h / 2, w, h, fill, line, 5, 2)
        for i in range(n):
            self.line([(x - w * .3, y - h * .28 + i * h * .18), (x + w * (.3 if i % 2 == 0 else .12), y - h * .28 + i * h * .18)], line, 2)

    def key(self, x, y, s=12, color="sun"):
        self.dot(x - s, y, s * .7, color)
        self.dot(x - s, y, s * .28, "bg")
        self.line([(x - s * .4, y), (x + s * 1.3, y)], color, s * .35)
        self.line([(x + s * 1.2, y), (x + s * 1.2, y + s * .5)], color, s * .3)
        self.line([(x + s * .7, y), (x + s * .7, y + s * .5)], color, s * .3)

    def car(self, x, y, color="warm"):
        self.box(x - 13, y - 17, 26, 14, color, r=6)
        self.box(x - 21, y - 9, 42, 14, color, r=5)
        self.box(x - 9, y - 14, 18, 7, "#eaf6f7", r=2)
        for dx in (-12, 12):
            self.dot(x + dx, y + 6, 5, "ink")

    def wave(self, x1, x2, y, amp, color, seed=0, gap=7):
        x, i = x1, 0
        while x <= x2:
            h = amp * (.35 + .65 * abs(math.sin(i * 1.7 + seed) * math.cos(i * .6 + seed)))
            self.line([(x, y - h), (x, y + h)], color, 3.5)
            x, i = x + gap, i + 1

    def glass(self, x, y, r=20):
        self.line([(x + r * .7, y + r * .7), (x + r * 1.6, y + r * 1.6)], "ink", 6)
        self.dot(x, y, r, None, "ink", 4)

    def frame(self, title, caption, step, total):
        self.text(16, 23, title, 19, "accent", "lm")
        for i in range(total):
            self.dot(W - 18 - (total - 1 - i) * 16, 23, 5, "warm" if i == step else "line")
        self.box(0, 336, W, 64, "tint", r=0)
        words, rows = caption.split(), [""]
        for w in words:
            trial = (rows[-1] + " " + w).strip()
            if self.d.textlength(trial, font(23)) / SS > W - 30:
                rows.append(w)
            else:
                rows[-1] = trial
        assert len(rows) <= 2, caption
        for i, row in enumerate(rows):
            self.text(W / 2, 368 + (i - (len(rows) - 1) / 2) * 27, row, 23)
