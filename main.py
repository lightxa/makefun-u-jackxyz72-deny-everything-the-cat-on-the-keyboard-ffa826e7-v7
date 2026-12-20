"""Deny Everything: a cat caught on the keyboard, wearing a halo.

Deterministic PIL drawing. Writes one 1024x1024 wordless PNG.
"""
import math
import os
import random

from PIL import Image, ImageDraw

SS = 2
W = 1024


class C:
    def __init__(self, img):
        self.d = ImageDraw.Draw(img, "RGBA")

    def _b(self, box):
        return [v * SS for v in box]

    def ell(self, box, **kw):
        self.d.ellipse(self._b(box), **kw)

    def rrect(self, box, r, **kw):
        self.d.rounded_rectangle(self._b(box), radius=r * SS, **kw)

    def poly(self, pts, **kw):
        self.d.polygon([(x * SS, y * SS) for x, y in pts], **kw)

    def line(self, pts, w=4, **kw):
        self.d.line([(x * SS, y * SS) for x, y in pts], width=int(w * SS), **kw)

    def arc(self, box, a0, a1, w=4, **kw):
        self.d.arc(self._b(box), a0, a1, width=int(w * SS), **kw)

    def pieslice(self, box, a0, a1, **kw):
        self.d.pieslice(self._b(box), a0, a1, **kw)


def gradient(c, top, bottom):
    for y in range(W):
        t = y / W
        col = tuple(int(top[i] + (bottom[i] - top[i]) * t) for i in range(3))
        c.line([(0, y), (W, y)], w=1.2, fill=col)


def draw():
    img = Image.new("RGB", (W * SS, W * SS), (24, 34, 54))
    c = C(img)
    rng = random.Random(7)
    gradient(c, (30, 46, 78), (16, 22, 40))

    # wall glow behind monitor
    for r in range(360, 60, -40):
        c.ell((300 - r, 300 - r, 300 + r, 300 + r), fill=(70, 130, 170, 14))

    # ---- monitor with gibberish (abstract glyph marks, no letters) ----
    c.rrect((38, 58, 578, 528), 26, fill=(18, 20, 30))
    c.rrect((62, 82, 554, 478), 14, fill=(168, 232, 240))
    c.rrect((62, 82, 554, 478), 14, outline=(240, 255, 255), width=3 * SS)
    # title bar dots
    for i, col in enumerate([(240, 110, 100), (250, 200, 90), (120, 220, 150)]):
        c.ell((84 + i * 34, 98, 106 + i * 34, 120), fill=col)
    c.line([(200, 109), (430, 109)], w=10, fill=(120, 190, 205))
    # gibberish rows: jittery glyph-like strokes, denser toward the bottom
    for row in range(9):
        y = 152 + row * 36
        x = 88
        end = 520 - (row % 3) * 70
        while x < end:
            gw = rng.choice([10, 14, 18, 24])
            kind = rng.randrange(4)
            col = (28, 74, 104) if row < 7 else (196, 60, 70)
            if kind == 0:
                c.line([(x, y + 14), (x + gw // 2, y), (x + gw, y + 14)], w=5, fill=col, joint="curve")
            elif kind == 1:
                c.ell((x, y, x + gw, y + 16), outline=col, width=4 * SS)
            elif kind == 2:
                c.line([(x, y + 16), (x + gw, y)], w=5, fill=col)
                c.line([(x, y + 8), (x + gw, y + 8)], w=4, fill=col)
            else:
                c.line([(x + gw // 2, y - 2), (x + gw // 2, y + 16)], w=5, fill=col)
                c.ell((x + gw // 2 - 4, y - 12, x + gw // 2 + 4, y - 4), fill=col)
            x += gw + rng.choice([8, 12, 20])
    # cursor block blinking at the end of the crime
    c.rrect((452, 432, 482, 462), 4, fill=(196, 60, 70))
    # monitor stand
    c.poly([(268, 528), (348, 528), (376, 596), (240, 596)], fill=(18, 20, 30))
    c.rrect((196, 592, 420, 620), 12, fill=(24, 28, 42))

    # ---- desk ----
    c.poly([(0, 640), (1024, 640), (1024, 1024), (0, 1024)], fill=(94, 62, 44))
    c.line([(0, 640), (1024, 640)], w=8, fill=(128, 88, 58))
    for i in range(5):
        y = 700 + i * 72
        c.line([(0, y), (1024, y - 26)], w=3, fill=(78, 50, 36))

    # ---- keyboard in perspective, cat sits on it ----
    c.poly([(70, 742), (954, 742), (1024, 1024), (0, 1024)], fill=(34, 38, 54))
    rows = 4
    for r in range(rows):
        t0, t1 = r / rows, (r + 1) / rows
        y0 = 758 + (1006 - 758) * t0
        y1 = 758 + (1006 - 758) * t1
        lx0, rx0 = 96 - 84 * t0, 928 + 84 * t0
        lx1, rx1 = 96 - 84 * t1, 928 + 84 * t1
        cols = 12
        for k in range(cols):
            s0, s1 = k / cols, (k + 1) / cols
            gap = 5
            pts = [
                (lx0 + (rx0 - lx0) * s0 + gap, y0 + gap),
                (lx0 + (rx0 - lx0) * s1 - gap, y0 + gap),
                (lx1 + (rx1 - lx1) * s1 - gap, y1 - gap),
                (lx1 + (rx1 - lx1) * s0 + gap, y1 - gap),
            ]
            pressed = (r == 1 and k in (8, 9)) or (r == 2 and k == 9)
            c.poly(pts, fill=(255, 214, 110) if pressed else (196, 206, 224))
            c.line([pts[0], pts[1]], w=3, fill=(240, 246, 255))

    orange = (244, 150, 62)
    orange_d = (214, 110, 38)
    cream = (255, 238, 214)
    ink = (42, 30, 26)

    # ---- tail curling round the keyboard, tip pointing at the screen ----
    tail = [(430, 880), (300, 930), (180, 920), (120, 850), (150, 770), (230, 740)]
    c.line(tail, w=64, fill=orange, joint="curve")
    for (x, y) in tail[1:-1]:
        c.line([(x - 18, y - 26), (x + 14, y + 26)], w=14, fill=orange_d)
    c.ell((196, 706, 268, 778), fill=cream)

    # ---- body ----
    c.ell((398, 520, 900, 940), fill=orange)
    c.ell((520, 640, 790, 940), fill=cream)
    for i in range(4):  # side stripes
        y = 600 + i * 66
        c.arc((410, y, 560, y + 90), 90, 210, w=16, fill=orange_d)
        c.arc((750, y, 900, y + 90), -30, 90, w=16, fill=orange_d)

    # ---- raised shrug paw (the denial) ----
    c.line([(470, 660), (372, 566)], w=86, fill=orange)
    c.ell((300, 486, 436, 622), fill=orange)
    c.ell((330, 540, 406, 612), fill=(250, 178, 178))  # main pad
    for dx, dy in [(-52, -6), (-18, -30), (20, -30), (52, -4)]:
        c.ell((368 + dx - 17, 540 + dy - 17, 368 + dx + 17, 540 + dy + 17), fill=(250, 178, 178))

    # ---- head ----
    hx, hy, hr = 652, 392, 218
    # ears
    c.poly([(hx - 196, hy - 96), (hx - 168, hy - 268), (hx - 44, hy - 168)], fill=orange)
    c.poly([(hx + 196, hy - 96), (hx + 168, hy - 268), (hx + 44, hy - 168)], fill=orange)
    c.poly([(hx - 172, hy - 118), (hx - 156, hy - 222), (hx - 78, hy - 158)], fill=(250, 178, 178))
    c.poly([(hx + 172, hy - 118), (hx + 156, hy - 222), (hx + 78, hy - 158)], fill=(250, 178, 178))
    c.ell((hx - hr, hy - hr, hx + hr, hy + hr), fill=orange)
    # forehead stripes
    for dx in (-64, 0, 64):
        c.line([(hx + dx, hy - 208), (hx + dx * 0.8, hy - 140)], w=17, fill=orange_d)
    # cheek stripes
    for s in (-1, 1):
        for i in range(3):
            y = hy + 6 + i * 44
            c.line([(hx + s * 206, y), (hx + s * 148, y + 16)], w=13, fill=orange_d)
    # muzzle
    c.ell((hx - 128, hy + 62, hx + 128, hy + 206), fill=cream)
    # huge innocent eyes, pupils slid toward the screen
    for s in (-1, 1):
        ex = hx + s * 92
        c.ell((ex - 58, hy - 84, ex + 58, hy + 62), fill=(255, 255, 255))
        c.ell((ex - 44, hy - 66, ex + 22, hy + 44), fill=(52, 140, 92))
        c.ell((ex - 30, hy - 48, ex + 6, hy + 30), fill=ink)
        c.ell((ex - 24, hy - 44, ex - 4, hy - 24), fill=(255, 255, 255))
        c.ell((ex + 2, hy + 8, ex + 16, hy + 22), fill=(255, 255, 255))
        # raised innocent brows
        c.arc((ex - 62, hy - 150, ex + 62, hy - 66), 200, 340, w=13, fill=orange_d)
    # nose and tiny denying mouth
    c.poly([(hx - 26, hy + 96), (hx + 26, hy + 96), (hx, hy + 128)], fill=(236, 110, 130))
    c.arc((hx - 46, hy + 116, hx + 2, hy + 162), 20, 160, w=8, fill=ink)
    c.arc((hx - 2, hy + 116, hx + 46, hy + 162), 20, 160, w=8, fill=ink)
    # whiskers
    for s in (-1, 1):
        for i, dy in enumerate((-14, 12, 38)):
            c.line([(hx + s * 108, hy + 108 + dy // 2),
                    (hx + s * 268, hy + 84 + dy)], w=5, fill=(255, 250, 240))
    # blush
    for s in (-1, 1):
        c.ell((hx + s * 150 - 42, hy + 66, hx + s * 150 + 42, hy + 110), fill=(250, 160, 140, 130))

    # tilted halo, because obviously innocent
    c.arc((hx - 118, hy - 330, hx + 118, hy - 252), 0, 360, w=20, fill=(255, 214, 84))
    c.arc((hx - 118, hy - 330, hx + 118, hy - 252), 200, 320, w=20, fill=(255, 240, 170))

    # ---- paw still planted on the glowing keys ----
    c.line([(800, 700), (846, 838)], w=92, fill=orange)
    c.ell((760, 800, 946, 940), fill=orange)
    c.ell((760, 800, 946, 940), outline=orange_d, width=6 * SS)
    c.ell((806, 856, 900, 922), fill=(250, 178, 178))
    for i in range(4):  # toe beans pressing down
        x = 800 + i * 36
        c.line([(x, 880), (x, 916)], w=7, fill=orange_d)
    # keycaps flying off
    for (x, y, a) in [(930, 760, 18), (884, 690, -24), (966, 660, 40)]:
        pts = []
        for dx, dy in [(-30, -22), (30, -22), (30, 22), (-30, 22)]:
            ca, sa = math.cos(math.radians(a)), math.sin(math.radians(a))
            pts.append((x + dx * ca - dy * sa, y + dx * sa + dy * ca))
        c.poly(pts, fill=(230, 238, 250))
        c.line([pts[0], pts[1]], w=5, fill=(255, 255, 255))
    # impact starbursts where paw meets keys
    for (x, y) in [(770, 900), (940, 900)]:
        for a in range(0, 360, 45):
            x2 = x + 34 * math.cos(math.radians(a))
            y2 = y + 34 * math.sin(math.radians(a))
            c.line([(x + 14 * math.cos(math.radians(a)), y + 14 * math.sin(math.radians(a))),
                    (x2, y2)], w=7, fill=(255, 224, 120))

    # sweat drop of pure innocence
    c.poly([(hx + 238, hy - 150), (hx + 208, hy - 84), (hx + 268, hy - 84)], fill=(140, 210, 250))
    c.ell((hx + 208, hy - 104, hx + 268, hy - 44), fill=(140, 210, 250))
    c.ell((hx + 222, hy - 92, hx + 240, hy - 66), fill=(220, 245, 255))

    return img.resize((W, W), Image.LANCZOS)


def main():
    out = os.environ.get("OUTPUT", "/output/entry.png")
    try:
        os.makedirs(os.path.dirname(out) or ".", exist_ok=True)
        draw().save(out)
    except OSError:
        os.makedirs("output", exist_ok=True)
        draw().save(os.path.join("output", "entry.png"))


if __name__ == "__main__":
    main()
