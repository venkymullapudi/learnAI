"""One function per animation. k is the step number, p runs from 0 to 1 within that step."""
import math

from .draw import lerp, seg

SCENES = {}


def scene(name, title, *steps):
    def add(fn):
        SCENES[name] = (title, steps, fn)
        return fn
    return add


def at(k, p, step, a=0.0, b=0.6):
    """Progress of something that happens during one step: 0 before it, 1 after it."""
    return 0 if k < step else 1 if k > step else seg(p, a, b)


@scene("01", "Guess the next word",
       ("The model reads the words so far", 2.6), ("The last word looks back at all the others", 3),
       ("Every possible next word gets a score", 3), ("It picks one and adds it to the sentence", 3),
       ("Then it does the whole thing again", 3.6))
def next_word(c, k, p):
    words, w, x0 = ["The", "cat", "sat", "on", "the"], 82, 62
    xs = [x0 + i * 88 for i in range(7)]
    for i, s in enumerate(words):
        a = at(k, p, 0, i * .1, .2 + i * .1)
        if a > 0:
            c.card(xs[i], 150 - 20 * (1 - a), w, 44, s, "tint" if not (k == 1 and i == 4) else "sun", "ink" if not (k == 1 and i == 4) else "dark", 21)
    if k == 1:
        for i in range(4):
            a, h = seg(p, .08 + i * .1, .35 + i * .1), 30 + (4 - i) * 11
            pts = [(lerp(xs[4], xs[i], t / 20 * a), 126 - h * math.sin(math.pi * t / 20 * a)) for t in range(21)]
            if a > 0:
                c.line(pts, "warm", [2, 7, 4, 2][i])
    if k >= 2:
        again = k == 4
        table = [("and", 52), ("again", 30), (".", 18)] if again else [("mat", 61), ("sofa", 30), ("moon", 9)]
        for i, (s, v) in enumerate(table):
            y, g = 222 + i * 36, seg(p, .05, .45) if k in (2, 4) else 1
            best = i == 0 and (k == 3 or (again and p > .5))
            c.text(170, y, s, 21, anchor="rm")
            c.box(184, y - 12, 300 * v / 61 * g, 24, "warm" if best else "accent", r=6)
            c.text(196 + 300 * v / 61 * g, y, f"{round(v * g)}%", 20, "soft", "lm")
    a = at(k, p, 3)
    if a > 0:
        c.card(xs[5], lerp(215, 150, a), w, 44, "mat", "warm", "on", 21)
    a = seg(p, .55, .8) if k == 4 else 0
    if a > 0:
        c.card(xs[6], lerp(215, 150, a), w, 44, "and", "warm", "on", 21)


@scene("02", "One waiter, three tables",
       ("One waiter, three hungry tables", 2.4), ("Take an order, hand it to the kitchen", 3),
       ("While that cooks, take the next orders", 3.4), ("A dish is ready? Now deliver it", 3.6),
       ("The waiting overlaps: 7 minutes instead of 15", 3.8))
def waiter(c, k, p):
    xs = [110, 320, 530]
    if k == 4:
        g = seg(p, .05, .5)
        for row, (name, y) in enumerate((("One table at a time", 74), ("Overlapping", 210))):
            c.text(30, y, name, 21, anchor="lm")
            for i in range(3):
                start = i * 5 if row == 0 else i
                yy = y + 34 + (i * 26 if row else 0)
                for s, d, col in ((start, 1, "warm"), (start + 1, 4, "accent")):
                    vis = min(d, max(0, g * 15 - s))
                    c.box(30 + s * 35, yy - 10, vis * 35 - 2, 21, col, r=4)
        c.text(610, 146, "15 min", 22, "bad", "rm")
        c.text(610, 270, "7 min", 26, "good", "rm")
        c.text(30, 146, "orange: ordering, other: cooking", 17, "soft", "lm")
        return
    c.box(20, 52, 600, 92, "tint")
    c.text(320, 66, "Kitchen", 17, "soft")
    cook = [at(k, p, 1, .6, 1) * .3 + at(k, p, 2, 0, 1) * .7, at(k, p, 2, .25, 1) * .6 + at(k, p, 3, 0, .3) * .4, at(k, p, 2, .65, 1) * .3 + at(k, p, 3, 0, .6) * .7]
    out = [at(k, p, 3, .16, .3), at(k, p, 3, .43, .57), at(k, p, 3, .71, .85)]
    ordered = [k > 1 or (k == 1 and p > .55), k > 2 or (k == 2 and p > .25), k > 2 or (k == 2 and p > .65)]
    for i, x in enumerate(xs):
        if ordered[i]:
            c.box(x - 60, 116, 120, 14, "line", r=7)
            c.box(x - 60, 116, 120 * cook[i], 14, "good" if cook[i] > .99 else "warm", r=7)
            c.text(x, 95, "ready!" if cook[i] > .99 else "cooking", 18, "good" if cook[i] > .99 else "ink")
        c.box(x - 58, 292, 116, 12, "accent", r=5)
        c.person(x, 246, 20, ["warm", "sun", "good"][i], "happy" if out[i] == 1 or k == 0 else "flat")
        c.box(x - 58, 292, 116, 30, "accent", r=5)
        if out[i] > 0:
            c.pizza(x + 40, lerp(130, 276, out[i]), 18)
    if k == 0:
        wx = 215
    elif k == 1:
        wx = lerp(215, 110, seg(p, 0, .4)) + 30
    elif k == 2:
        wx = lerp(140, 350, seg(p, 0, .22)) + 210 * seg(p, .4, .62)
    else:
        wx = lerp(560, 140, seg(p, 0, .15)) + 210 * seg(p, .3, .42) + 210 * seg(p, .57, .7)
    c.robot(wx, 190, 17)
    a = seg(p, .4, .6) if k == 1 else 0
    if 0 < a < 1:
        c.page(110, lerp(200, 110, a), 22, 28, "sun", "dark", 3)


@scene("03", "The pizza that was ordered twice",
       ("You order a pizza. Your order number is 42", 3), ("The shop starts baking, then the line goes dead", 3.2),
       ("Did the order go through? You cannot tell", 2.8), ("So you ask again, with the same number", 3),
       ("The shop checks its list: 42 is already there", 3.2), ("One pizza arrives, not two", 3))
def order_twice(c, k, p):
    c.dash(150, 160, 420, 160, "line", 3)
    c.person(90, 140, 32, "warm", "oh" if k == 2 else "sad" if k == 1 and p > .6 else "happy")
    c.box(425, 70, 195, 240, "tint")
    c.box(425, 70, 195, 34, "warm", r=8)
    c.text(522, 87, "Pizza shop", 20, "on")
    c.robot(470, 160, 22)
    c.box(515, 122, 92, 104, "bg", "line", 6)
    c.text(561, 138, "Orders", 17, "soft")
    c.text(561, 164, "41", 20, "soft")
    if k >= 1 or p > .75:
        if k == 4:
            c.box(526, 176, 70, 28, "sun", r=6)
        c.text(561, 190, "42", 22, "dark" if k == 4 else "ink")
    if k in (0, 3):
        c.card(lerp(170, 375, seg(p, .1, .7)), 160, 90, 38, "no. 42", "sun", "dark", 20)
    if k == 1:
        a = seg(p, .15, .5)
        c.card(lerp(400, 300, a), 160, 60, 38, "OK", "good", "on", 20)
        if p > .5:
            c.cross(300, 160, 26)
    if k == 2:
        c.bubble(200, 90, 180, 44, "Hello? Hello?", (124, 128))
    if k == 4:
        c.tick(612, 190, 8)
        c.bubble(300, 90, 220, 44, "Got it already!", (446, 142))
    if k >= 1:
        c.pizza(lerp(470, 90, at(k, p, 5, .1, .65)), 262, 26)
        if k < 5:
            c.text(560, 262, "baking", 19, "soft")
    if k == 5 and p > .65:
        c.text(230, 262, "1 order = 1 pizza", 22, "good")


@scene("04", "Find Nina's parcel",
       ("Nina wants her parcel. There are 12 boxes", 2.6), ("Without an index: open every box", 4),
       ("With an index: look up her name first", 2.8), ("Then go straight to box 9", 2.8),
       ("12 looks against 2. Now picture 12 million boxes", 3.6))
def parcel(c, k, p):
    scan = at(k, p, 1, .02, .85) * 12 if k != 1 else min(12, p / .85 * 12)
    jump = at(k, p, 3, 0, .5)
    for row, y in ((0, 122), (1, 262)):
        for i in range(12):
            x = 47 + i * 49.6
            hit = i == 8 and ((row == 0 and scan > 8) or (row == 1 and jump == 1))
            looked = row == 0 and i < int(scan)
            c.box(x - 21, y - 21, 42, 42, "good" if hit else "sun" if looked else "tint", "line", 5)
            c.text(x, y, str(i + 1), 19, "on" if hit else "dark" if looked else "soft")
    c.text(26, 76, "No index", 21, anchor="lm")
    c.text(26, 212, "Index", 21, anchor="lm")
    if k == 1 and p < .87:
        c.glass(47 + min(11, int(scan)) * 49.6, 122, 19)
    if k >= 1:
        c.text(614, 76, f"{int(scan)} looks", 21, "bad" if scan >= 12 else "ink", "rm")
    if k >= 2:
        a = at(k, p, 2)
        c.card(230, 212, 210 * a + 6, 34, "Nina: box 9" if a > .95 else "", "sun", "dark", 20)
        c.text(614, 212, "2 looks" if jump == 1 else "1 look", 21, "good" if jump == 1 else "ink", "rm")
    if 0 < jump and k == 3:
        c.arrow(230, 231, lerp(232, 47 + 8 * 49.6, jump), lerp(234, 239, jump), "warm", 4)


@scene("05", "Two shop assistants",
       ("You ask for a rain jacket", 2.6), ("One assistant matches the exact words", 3.2),
       ("The other matches the meaning", 3.2), ("Things on both lists move to the top", 3.8))
def assistants(c, k, p):
    if k < 3:
        c.person(320, 92, 24, "warm")
        c.bubble(320, 188, 190, 42, '"rain jacket"', (320, 162), 21, "sun", "dark")
    lists = [("Words", 110, ["Jacket potato", "Rain jacket", "Rain gauge"], 1, "accent"),
             ("Meaning", 530, ["Raincoat", "Rain jacket", "Umbrella"], 2, "warm")]
    for name, x, rows, step, col in lists:
        if k >= step:
            c.robot(x, 82, 18, col)
            c.text(x, 136, name, 19, "soft")
            for i, s in enumerate(rows):
                a = at(k, p, step, .1 + i * .13, .3 + i * .13)
                if a > 0:
                    both = k == 3 and s == "Rain jacket"
                    c.card(x, 174 + i * 48, 184, 40, f"{i + 1}  {s}", "sun" if both else "tint", "dark" if both else "ink", 19)
    if k == 3:
        c.text(320, 72, "Merged", 21, "good")
        for i, s in enumerate(["Rain jacket", "Raincoat", "Jacket potato"]):
            a = seg(p, .1 + i * .14, .35 + i * .14)
            if a > 0:
                c.card(320, 116 + i * 54 + 20 * (1 - a), 190, 44, f"{i + 1}  {s}", "good" if i == 0 else "tint", "on" if i == 0 else "ink", 19)


@scene("06", "The open-book exam",
       ("A customer asks a question", 2.8), ("Search the handbook for likely pages", 3.2),
       ("Read them properly and drop the weak one", 3.2), ("Give the model the question and the pages", 3),
       ("It answers, and says which page it used", 3.6))
def open_book(c, k, p):
    if k < 4:
        c.card(320, 72, 590, 42, "Can I return headphones I have opened?", "sun", "dark", 21)
    picked, drop = {1: 0, 4: 1, 6: 2}, at(k, p, 2, .35, .75)
    names = ["p. 12 Returns", "p. 31 Hygiene", "p. 58 Radios"]
    if k <= 1:
        for i in range(8):
            x, on = 75 + i * 70, k == 1 and i in picked and p > .2 + i * .07
            c.page(x, 200 - (14 if on else 0), 50, 66, "sun" if on else "tint", "dark" if on else "accent", 4)
        if k == 1 and p < .75:
            c.glass(75 + 490 * seg(p, 0, .75), 190, 22)
        c.text(320, 290, "pages from the handbook" if k == 0 else "3 look useful", 20, "soft")
    elif k <= 3:
        for i, s in enumerate(names):
            if i == 2 and (k == 3 or drop == 1):
                continue
            x, y = 120 + i * 200, 180
            if i == 2:
                y += 160 * drop
            if k == 3:
                a = seg(p, .15, .6)
                x, y = lerp(x, 320, a), lerp(y, 225, a)
                if a > .97:
                    continue
            if y < 300:
                c.page(x, y, 60, 78, "tint", "accent", 4)
                if k == 2:
                    c.text(x, y + 60, s, 19)
                    if p > .3:
                        c.cross(x + 38, y - 34, 9) if i == 2 else c.tick(x + 38, y - 34, 11)
        if k == 3:
            c.robot(320, 235, 34, mood="oh" if p < .6 else "happy")
    else:
        c.robot(80, 190, 32)
        a = seg(p, .05, .5)
        rows = ["Not for a change of mind once the seal", "is broken. [31]", "If they are faulty, yes. [12]"]
        c.box(150, 66, 474, 130, "tint", r=14)
        left = a * sum(map(len, rows))
        for i, r in enumerate(rows):
            c.text(166, 96 + i * 34, r[:max(0, int(left))], 21, anchor="lm")
            left -= len(r)
        if p > .5:
            for i, s in enumerate(["[12] Returns, page 12", "[31] Hygiene, page 31"]):
                c.card(387, 232 + i * 46, 300, 38, s, "sun", "dark", 20)


@scene("07", "Book us a table",
       ("Goal: dinner for six on Friday", 2.8), ("Think, act, look: first it checks the diaries", 3.6),
       ("Think, act, look: 7:00 is full, 7:30 is free", 3.6), ("Booking costs money, so it asks you first", 3.4),
       ("Approved. It books, checks and stops", 3.4))
def table(c, k, p):
    cx, cy, r = 150, 190, 82
    nodes = [("Think", -90), ("Act", 30), ("Look", 150)]
    for i in range(3):
        a1, a2 = [math.radians(nodes[i][1] + d) for d in (30, 90)]
        c.line([(cx + r * math.cos(lerp(a1, a2, t / 12)), cy + r * math.sin(lerp(a1, a2, t / 12))) for t in range(13)], "line", 4)
    turn = -90 + 360 * min(1, p / .8) if k in (1, 2, 4) else -90
    near = min(range(3), key=lambda i: abs((turn - nodes[i][1] + 180) % 360 - 180))
    for i, (s, a) in enumerate(nodes):
        x, y = cx + r * math.cos(math.radians(a)), cy + r * math.sin(math.radians(a))
        on = k and i == near and k != 3
        c.card(x, y, 82, 42, s, "accent" if on else "tint", "on" if on else "ink", 20)
    if k in (1, 2, 4) and p < .8:
        c.dot(cx + r * math.cos(math.radians(turn)), cy + r * math.sin(math.radians(turn)), 9, "warm")
    c.robot(cx, cy - 6, 20, mood="flat" if k == 3 and p < .6 else "happy")
    c.box(290, 52, 334, 268, "tint", r=12)
    log = [(0, .2, "Goal: 6 people, Friday", "ink"), (1, .35, "Check six diaries", "ink"), (1, .7, "  all free after 6:30", "good"),
           (2, .35, "Search for tables", "ink"), (2, .7, "  7:00 full, 7:30 free", "good"), (3, .15, "Ask: book 7:30?", "warm"),
           (3, .65, "  you said yes", "good"), (4, .6, "Booked. Done!", "good")]
    for i, (s, t, line, col) in enumerate(log):
        if k > s or (k == s and p >= t):
            c.text(306, 76 + i * 31, line, 20, col, "lm")


@scene("08", "One plug for every tool",
       ("Three apps, three tools, nine custom cables", 3.2), ("With one shared plug, everyone connects once", 3.2),
       ("The app asks: what can you do?", 3.2), ("It calls a tool with clear inputs", 3.2), ("The answer comes back in the agreed shape", 3.4))
def plug(c, k, p):
    ys = [86, 180, 274]
    if k < 2:
        g, hub = seg(p, .05, .55), k == 1
        for i, y in enumerate(ys):
            if hub:
                c.line([(130, y), (lerp(130, 320, g), lerp(y, 180, g))], "good", 4)
                c.line([(510, y), (lerp(510, 320, g), lerp(y, 180, g))], "good", 4)
            else:
                for j, z in enumerate(ys):
                    t = seg(p, .03 * (i * 3 + j), .3 + .03 * (i * 3 + j))
                    c.line([(130, y), (lerp(130, 510, t), lerp(y, z, t))], ["warm", "accent", "bad"][(i + j) % 3], 3)
        for i, y in enumerate(ys):
            c.card(82, y, 116, 50, ["Chat app", "Editor", "Help desk"][i], "accent", "on", 20)
            c.card(558, y, 116, 50, ["Calendar", "Files", "Orders"][i], "sun", "dark", 20)
        if hub and g > .8:
            c.card(320, 180, 110, 62, "MCP", "good", "on", 26)
        c.text(320, 312, "6 connections" if hub and g > .8 else "9 cables" if not hub and p > .6 else "", 20, "good" if hub else "bad")
        return
    c.robot(80, 160, 30)
    c.text(80, 240, "App", 20, "soft")
    c.box(500, 100, 124, 130, "sun", r=12)
    c.text(562, 128, "Orders", 20, "dark")
    c.text(562, 168, "find", 19, "dark")
    c.text(562, 198, "refund", 19, "dark")
    c.text(562, 252, "Server", 20, "soft")
    c.line([(125, 165), (498, 165)], "good", 5)
    out, back = seg(p, .05, .4), seg(p, .5, .85)
    if k == 2:
        if p < .5:
            c.card(lerp(205, 410, out), 165, 150, 44, "What tools?", "accent", "on", 20)
        else:
            c.card(lerp(410, 215, back), 165, 160, 44, "find, refund", "sun", "dark", 20)
    if k == 3:
        c.card(lerp(225, 390, out), 165, 190, 68, "tool: find\norder: A17", "accent", "on", 20)
    if k == 4:
        c.card(lerp(390, 235, seg(p, .05, .5)), 165, 190, 68, "status: posted\narrives: Tuesday", "good", "on", 20)
        if p > .55:
            c.bubble(170, 80, 220, 40, "It comes Tuesday!", (92, 122), 20)


@scene("09", "The taste test",
       ("New recipe. Same ten taste tests as last time", 3), ("Judge every cake the same way", 3.8),
       ("9 out of 10! The old recipe only got 8", 3), ("But the one that failed is the nut-free cake", 3.2),
       ("A must-pass test failed, so it does not ship", 3.6))
def taste(c, k, p):
    for i in range(10):
        x, y = 70 + (i % 5) * 80, 108 + (i // 5) * 112
        bad = i == 6
        if bad and k >= 3:
            c.box(x - 38, y - 44, 76, 112, None, "bad", 10, 4)
        c.box(x - 25, y - 8, 50, 26, "#c98338", r=5)
        c.box(x - 25, y - 14, 50, 13, "good" if bad else "#f7c6cf", r=6)
        c.dot(x, y - 19, 5, "bad")
        if bad:
            c.text(x, y + 56, "nut-free", 16)
        if k > 1 or (k == 1 and p > .05 + i * .08):
            c.cross(x, y + 34, 9) if bad else c.tick(x, y + 34, 11)
    n = 10 if k > 1 else int(max(0, min(10, (p - .05) / .08 + 1))) if k == 1 else 0
    ok = n - (n >= 7)
    c.box(448, 52, 176, 122, "tint", r=12)
    c.text(536, 74, "Score", 19, "soft")
    c.text(536, 112, f"{ok} / {n or 10}", 34, "good" if k < 3 else "ink")
    c.text(536, 152, "Old recipe: 8", 19, "soft")
    shut = at(k, p, 4, .05, .4)
    c.box(462, 222, 14, 92, "soft", r=3)
    a = -1.1 * (1 - shut)
    c.line([(469, 236), (469 + 140 * math.cos(a), 236 + 140 * math.sin(a) * .45)], "bad" if shut == 1 else "line", 11)
    if shut == 1:
        c.text(552, 270, "NOT YET", 25, "bad")
    else:
        c.text(552, 270, "Release", 20, "soft")


@scene("10", "Where is my answer?",
       ("Your answer took 4.2 seconds. Why?", 2.8), ("A trace times every step", 4),
       ("One step ate most of the time", 3), ("Fix that one first, and the wait almost halves", 3.8))
def trace(c, k, p):
    fix = at(k, p, 3, .1, .6)
    spans = [("Check access", .1), ("Find pages", .4), ("Rank pages", .3), ("Order lookup", lerp(2.5, .8, fix)), ("Write answer", .9)]
    t, clock = 0, at(k, p, 1, 0, .85) * 4.2 if k != 1 else min(1, p / .85) * 4.2
    total = sum(s for _, s in spans)
    c.box(170, 62, 440 * total / 4.2, 26, "tint", r=6)
    c.text(158, 75, "Whole request", 19, anchor="rm")
    c.text(182, 75, f"{total:.1f} s", 19, "good" if fix == 1 else "ink", "lm")
    for i, (s, d) in enumerate(spans):
        y = 118 + i * 43
        shown = d if k > 1 else max(0, min(d, clock - t))
        slow = i == 3 and k >= 2
        c.text(158, y, s, 19, "warm" if slow else "ink", "rm")
        c.box(170 + t * 440 / 4.2, y - 13, max(shown * 440 / 4.2, 3 if shown else 0), 26, "warm" if slow else "accent", r=5)
        if shown >= d - .001 and k:
            x = 170 + (t + d) * 440 / 4.2
            c.text(x + 8 if x < 540 else 170 + t * 440 / 4.2 - 8, y, f"{d:.1f} s", 18, "soft", "lm" if x < 540 else "rm")
        t += d
    if k == 0:
        c.person(330, 160, 34, "warm", "flat")
        c.bubble(480, 130, 180, 44, "Still waiting...", (372, 158), 20)
    if k == 2:
        c.glass(345 + 20 * math.sin(p * 6), 246, 24)


@scene("11", "The sneaky letter",
       ("Your helper reads the post for you", 2.8), ("One letter hides an order inside it", 3.2),
       ("The helper is fooled and fetches the key", 3.2), ("But the door has its own rule: keys stay in", 3.2),
       ("Fooled helper, safe house", 3))
def letter(c, k, p):
    c.box(20, 60, 420, 262, "tint", r=12)
    c.text(36, 80, "Your house", 18, "soft", "lm")
    c.person(590, 160, 24, "dark" if c.t["bg"] == "#ffffff" else "soft", "happy" if k < 3 else "sad")
    c.box(568, 142, 44, 11, "ink", r=4)
    c.text(576, 254, "Trickster", 18, "soft")
    go = at(k, p, 2, .35, .9)
    x = lerp(110, 330, go) - 220 * at(k, p, 4, .05, .5)
    if k < 2:
        a = at(k, p, 0, .1, .6)
        c.box(lerp(520, 200, a), 130, 190, 150, "bg", "line", 6)
        lx = lerp(520, 200, a) + 95
        if lx + 90 < 638:
            c.text(lx, 156, "Dear friend,", 19)
            c.text(lx, 182, "lovely weather!", 19)
        if k == 1:
            c.box(210, 204, 170, 64, "sun" if p > .2 else "bg", r=6)
            if p > .2:
                c.text(295, 223, "Helper: post me", 18, "dark")
                c.text(295, 247, "the house key", 18, "dark")
    c.robot(x, 180, 30, mood="oh" if k in (1, 3) else "happy")
    if k in (2, 3) or (k == 4 and p < .5):
        c.key(x + 46, 212, 15, "warm")
    c.box(432, 60, 16, 90, "accent", r=3)
    c.box(432, 250, 16, 72, "accent", r=3)
    shut = at(k, p, 3, 0, .25)
    if shut > 0:
        c.box(434, 150, 12, 100 * shut, "bad", r=2)
        if shut == 1:
            c.card(300, 100, 200, 38, "Keys: not allowed", "bad", "on", 19)
    if k == 4 and p > .5:
        c.tick(250, 210, 34)


@scene("12", "Teach, look up or train?",
       ("A new cook makes three kinds of mistake", 2.8), ("Misread the order? Write a clearer note", 3.2),
       ("Does not know today's menu? Let them look it up", 3.4), ("Never quite your style? Now consider training", 3.4),
       ("Start on the left: cheap to try, easy to undo", 3.2))
def cook(c, k, p):
    bins = [("Prompt", "clearer note", 1), ("Retrieval", "today's menu", 2), ("Fine-tuning", "evening class", 3)]
    jobs = ["Misread\nthe order", "Unknown\nmenu", "Wrong\nstyle"]
    for i, (name, sub, cost) in enumerate(bins):
        x = 112 + i * 208
        c.box(x - 92, 206, 184, 116, "tint", "warm" if k == i + 1 or (k == 4 and i == 0) else "line", 12, 3)
        c.text(x, 268, name, 21)
        c.text(x, 292, sub, 18, "soft")
        for j in range(cost):
            c.dot(x - 11 * (cost - 1) + j * 22, 311, 7, "sun", "dark", 1)
    for i, s in enumerate(jobs):
        a, x = at(k, p, i + 1, .1, .6), 112 + i * 208
        sx = 190 + i * 145
        c.card(lerp(sx, x, a), lerp(108, 226, a) - 20 * math.sin(math.pi * a), 118 if a < .8 else 158, 56 if a < .8 else 36,
               s if a < .8 else ["Misread order", "Unknown menu", "Wrong style"][i], "warm" if a < 1 else "good", "on", 19)
    c.person(58, 90, 24, "accent", "sad" if k == 0 else "happy")
    c.box(36, 50, 44, 18, "line", r=8)
    if k == 4:
        g = seg(p, .05, .6)
        c.arrow(150, 140, lerp(170, 600, g), 140, "warm", 6, 16)
        c.text(330, 112, "more cost and effort", 20, "soft")


BATCH = [("A", 2), ("B", 6), ("C", 3), ("D", 4), ("E", 2), ("F", 3)]


@scene("13", "The barber with three chairs",
       ("Six customers, three chairs", 2.6), ("Old way: nobody sits until everyone is done", 4.6),
       ("New way: a free chair is filled at once", 4.6), ("Same barbers, same haircuts, done sooner", 3.6))
def barber(c, k, p):
    static, free = [], [0, 0, 0]
    for i, (n, d) in enumerate(BATCH):
        static.append((n, i % 3, 0 if i < 3 else 6, d))
    cont = []
    for n, d in BATCH:
        s = min(range(3), key=lambda j: free[j])
        cont.append((n, s, free[s], d))
        free[s] += d
    cols = ["accent", "warm", "good", "sun", "bad", "soft"]
    for title, y, jobs, step, end in (("Old way", 62, static, 1, 10), ("New way", 198, cont, 2, 8)):
        c.text(20, y, title, 20, anchor="lm")
        clock = 0 if k < step else end if k > step else min(1, p / .8) * end
        for j in range(3):
            c.box(80, y + 16 + j * 34, 500, 28, "tint", r=5)
            c.text(70, y + 30 + j * 34, f"{j + 1}", 18, "soft", "rm")
        for i, (n, s, start, d) in enumerate(jobs):
            v = min(d, max(0, clock - start))
            if v > 0:
                c.box(80 + start * 50, y + 16 + s * 34, v * 50 - 3, 28, cols[i], r=5)
                if v * 50 > 26:
                    c.text(80 + start * 50 + v * 25, y + 30 + s * 34, n, 18, "dark" if n == "D" else "on")
        if clock:
            c.line([(80 + clock * 50, y + 12), (80 + clock * 50, y + 118)], "ink", 2)
        if clock == end:
            c.text(610, y, f"{end} time slots", 20, "bad" if end == 10 else "good", "rm")
    if k == 0:
        c.text(330, y + 4 - 136, "customers:  " + "  ".join(n for n, _ in BATCH), 20, "warm")


@scene("14", "The fast chef and the slow trolley",
       ("The chef is fast. The trolley is slow", 2.8), ("One order per trip: the chef mostly waits", 4),
       ("Now eight orders share every trip", 4), ("Same trolley, same trips, eight times the food", 3.6))
def trolley(c, k, p):
    c.card(72, 160, 112, 170, "Memory\n(pantry)", "tint", "ink", 19, "line")
    c.card(568, 150, 112, 150, "", "tint", "ink", 19, "line")
    c.robot(568, 128, 26, mood="flat" if k == 1 else "happy")
    c.text(568, 208, "GPU chef", 18)
    c.line([(134, 222), (506, 222)], "line", 5)
    n = 8 if k >= 2 else 1
    phase = (p * 2.5) % 1 if k in (1, 2) else 0
    x = lerp(188, 450, seg(phase, 0, .5)) if phase < .5 else lerp(450, 188, seg(phase, .5, 1))
    if k in (0, 3):
        x = 300
    c.box(x - 44, 184, 88, 22, "warm", r=5)
    c.text(x, 172, "ingredients", 16, "soft")
    c.dot(x - 28, 214, 7, "ink")
    c.dot(x + 28, 214, 7, "ink")
    for i in range(n):
        c.dot(320 - (n - 1) * 17 + i * 34, 82, 14, "sun", "dark", 1)
    c.text(320, 114, f"{n} order{'s' if n > 1 else ''} waiting for this trip", 19, "soft")
    c.text(30, 284, "Chef busy", 20, anchor="lm")
    c.box(146, 270, 400, 28, "tint", r=6)
    f = .12 if k < 2 else lerp(.12, .96, at(k, p, 2, .1, .5))
    if k:
        c.box(146, 270, 400 * f, 28, "bad" if f < .5 else "good", r=6)
        c.text(556, 284, f"{f * 100:.0f}%", 20, "bad" if f < .5 else "good", "lm")


@scene("15", "Try the soup on one table",
       ("Twenty diners are happy with soup A", 2.8), ("Give soup B to one diner first", 3),
       ("All good, so give it to five", 3), ("Two of the five pull a face", 3),
       ("Stop. Everyone goes back to soup A", 3.2), ("Two bad bowls, not twenty", 3))
def soup(c, k, p):
    b = [set(), {2}, {2, 6, 11, 14, 18}, {2, 6, 11, 14, 18}, {2, 6, 11, 14, 18}, set()][k]
    prev = [set(), set(), {2}, b, b, b][k]
    for i in range(20):
        x, y = 62 + (i % 10) * 57, 96 + (i // 10) * 92
        is_b = i in b and (i in prev or p > .3)
        if k == 4 and p > .45:
            is_b = False
        bad = i in (6, 14) and (k == 3 and p > .3 or k == 4 and p <= .45)
        c.dot(x, y, 22, "warm" if is_b else "skin")
        c.face(x, y, 22, "sad" if bad else "happy")
        c.text(x, y + 38, "B" if is_b else "A", 19, "warm" if is_b else "soft")
    share = [0, 5, 25, 25, 25, 0][k]
    old = [0, 0, 5, 25, 25, 0][k]
    v = lerp(old, share, seg(p, .1, .4))
    if k == 4:
        v = lerp(25, 0, seg(p, .2, .5))
    if k == 5:
        c.text(320, 292, "2 of 20 affected, then fixed", 23, "good")
        return
    c.text(30, 292, "Soup B", 20, anchor="lm")
    c.box(116, 279, 400, 26, "tint", r=6)
    c.box(116, 279, 4 * v, 26, "warm", r=6)
    c.text(526, 292, f"{v:.0f}%", 20, "ink", "lm")
    if k == 4 and p < .8:
        c.card(320, 160, 200, 52, "ROLL BACK", "bad", "on", 25)


@scene("16", "Take the detour",
       ("Everyone uses the main bridge", 2.8), ("The bridge fails and cars pile up", 3.2),
       ("After a few failures, stop sending cars there", 3), ("Traffic takes the detour: slower, but moving", 3.4),
       ("Now and then, one test car tries the bridge", 3.2), ("It got through, so the bridge reopens", 3.2))
def detour(c, k, p):
    c.box(20, 128, 600, 40, "tint", r=6)
    c.line([(150, 148), (210, 262), (430, 262), (490, 148)], "tint", 40)
    c.box(262, 108, 116, 20, "soft", r=4)
    down = 1 <= k <= 4 and not (k == 4 and p > .5)
    c.box(262, 128, 116, 40, "bg" if down else "accent", "bad" if down else None, 4)
    c.text(320, 88, "Main model" + (" is down" if down else ""), 20, "bad" if down else "good")
    c.text(320, 304, "Backup model", 20, "warm" if k in (3, 4) else "soft")
    cols = ["warm", "accent", "good", "sun"]

    def way(t):
        pts = [(0, 148), (150, 148), (210, 262), (430, 262), (490, 148), (640, 148)]
        t *= 5
        i = min(4, int(t))
        return lerp(pts[i][0], pts[i + 1][0], t - i), lerp(pts[i][1], pts[i + 1][1], t - i)
    if k in (0, 5):
        for i in range(4):
            c.car(-60 + ((p * 1.6 + i / 4) % 1) * 740, 146, cols[i])
    if k in (1, 2):
        for i in range(4):
            c.car(min(236 - i * 50, -60 - i * 50 + (p if k == 1 else 1) * 640) - 50 * at(k, p, 2, 0, .25), 146, cols[i])
        if k == 1 and p > .55:
            c.cross(320, 148, 15)
    if k == 2 and p > .25 or k == 3 or k == 4 and p < .1:
        c.box(212, 122, 12, 52, "bad", r=3)
    if k in (3, 4):
        for i in range(4):
            c.car(*way((p * .8 + i / 4) % 1), cols[i])
    if k == 4:
        c.car(lerp(180, 420, seg(p, .1, .8)), 146, "bad")
        c.text(480, 88, "test car", 18, "bad")
    if k == 5 and p > .3:
        c.tick(420, 88, 12)


@scene("17", "The dish rack",
       ("One washes, one dries, the rack holds four", 2.8), ("The washer is faster, so the rack fills up", 3.4),
       ("Rack full: the washer has to wait", 3), ("A space opens, and the next plate goes in", 3.4),
       ("No limit? Then the pile grows until it falls", 3.4))
def rack(c, k, p):
    if k == 4:
        n = int(3 + 15 * min(1, p / .6))
        for i in range(n):
            tip = seg(p, .62, .85) * i * 10
            c.plate(320 + math.sin(i) * 5 + tip, 312 - i * 13 + (tip * i * .05 if i else 0), 22)
        c.robot(100, 180, 32, mood="happy")
        c.person(550, 180, 30, "warm", "oh")
        c.text(100, 270, "Producer", 19, "soft")
        c.text(550, 270, "Consumer", 19, "soft")
        return
    c.robot(90, 160, 32, mood="flat" if k == 2 else "happy")
    c.person(550, 156, 30, "warm", "happy")
    c.text(90, 262, "Washer", 20)
    c.text(550, 262, "Dryer", 20)
    c.box(190, 216, 260, 14, "soft", r=4)
    for i in range(5):
        c.box(190 + i * 63, 150, 8, 70, "soft", r=3)
    filled = [1, 1, 4, 4][k]
    if k == 1:
        filled = 1 + int(min(3, p / .22))
        frac = (p / .22) % 1
        if filled < 4:
            c.plate(lerp(130, 225 + filled * 63, seg(frac, 0, .8)), 180, 22)
    gone = at(k, p, 3, 0, .3)
    for i in range(filled):
        x = 225 + i * 63
        if k == 3 and i == 3:
            c.plate(lerp(x, 520, gone), 180, 22)
            if gone == 1:
                a = seg(p, .35, .75)
                c.plate(lerp(130, x, a), 180 - 60 * math.sin(math.pi * a), 22)
            continue
        c.plate(x, 180, 22)
    if k == 2:
        c.plate(136, 200, 22)
        c.bubble(130, 82, 150, 40, "I'll wait", (100, 118), 20)
    full = filled == 4 and not (k == 3 and .1 < p < .75)
    c.text(320, 262, "4 of 4: full" if full else f"{3 if k == 3 else filled} of 4", 21, "bad" if full else "good")


@scene("18", "Are you finished?",
       ('"Two pizzas, please..." and then a pause', 3.4), ("The hasty agent jumps in too early", 3),
       ("The patient one hears that more is coming", 3), ('"...and a salad." Now it answers', 3.6),
       ('"Wait!" The agent stops talking at once', 3.6))
def speak(c, k, p):
    c.person(46, 100, 20, "warm")
    c.robot(46, 230, 19)
    c.line([(90, 102), (620, 102)], "line", 2)
    c.line([(90, 236), (620, 236)], "line", 2)
    if k < 4:
        end = lerp(96, 236, min(1, p / .6)) if k == 0 else 236
        c.wave(96, end, 102, 26, "warm")
        if k < 3:
            w = seg(p, .6, .95) if k == 0 else 1
            c.box(246, 70, 84 * w, 64, "tint", r=6)
            if w == 1:
                c.text(288, 102, "pause", 19, "soft")
        if k == 1:
            c.wave(290, lerp(290, 480, seg(p, 0, .5)), 236, 22, "bad", 2)
            c.text(400, 188, '"Two pizzas, ordered!"', 20, "bad")
            if p > .5:
                c.cross(540, 236, 16)
        if k == 2:
            c.card(400, 236, 300, 48, "More to come? Wait", "tint", "good", 20)
        if k == 3:
            c.wave(334, lerp(334, 440, min(1, p / .35)), 102, 26, "warm", 1)
            if p > .45:
                c.wave(464, lerp(464, 612, min(1, (p - .45) / .4)), 236, 22, "good", 2)
                c.text(500, 188, '"Two pizzas and a salad"', 20, "good")
    else:
        stop = min(1, p / .45)
        c.wave(96, lerp(96, 300, stop), 236, 22, "good", 2)
        if p > .38:
            c.wave(290, lerp(290, 360, min(1, (p - .38) / .15)), 102, 28, "warm", 3)
            c.text(330, 58, '"Wait!"', 21, "warm")
        if p > .45:
            c.line([(306, 206), (306, 266)], "bad", 5)
            c.box(314, 220, 190, 32, "bg", r=0)
            c.text(320, 236, "stopped, listening", 20, "bad", "lm")


@scene("19", "The boarding gate",
       ("Every system gets a pass: what it is allowed to do", 3.2), ("The gate checks the pass at every trip", 3.2),
       ("This one swapped its bag after the check", 3.2), ("Not what was approved? Back to the desk", 3.4),
       ("A new check, a new pass, and off it goes", 3.4))
def gate(c, k, p):
    c.card(80, 82, 124, 52, "Check desk", "accent", "on", 19)
    c.box(392, 60, 22, 260, "tint", r=4)
    c.text(403, 46 + 6, "Gate", 18, "soft")
    c.card(540, 82, 160, 52, "Live service", "good", "on", 20)
    c.line([(20, 316), (620, 316)], "line", 4)

    def traveller(x, name, ok, bag, passok=True, mood="happy"):
        c.robot(x, 212, 26, mood=mood)
        c.box(x + 26, 270, 38, 34, bag, r=6)
        c.box(x + 37, 262, 16, 10, None, bag, 3, 3)
        c.card(x, 152, 104, 32, name, "sun", "dark", 18)
        if ok is not None:
            c.tick(x + 72, 152, 12) if ok else c.cross(x + 72, 152, 11)
    if k == 0:
        traveller(lerp(60, 110, seg(p)), "Pass: chat", None, "accent")
        if p > .5:
            c.card(272, 212, 170, 90, "approved:\nmodel v1\nstaff only", "tint", "ink", 19)
    if k == 1:
        x = lerp(110, 540, seg(p, .05, .9))
        traveller(x, "Pass: chat", True if x > 340 else None, "accent")
    if k >= 2:
        c.robot(604, 216, 20)
    if k == 2:
        traveller(lerp(70, 180, seg(p, 0, .5)), "Pass: help", None, "bad" if p > .3 else "accent")
        if p > .5:
            c.card(300, 278, 100, 50, "model\nv2?!", "bad", "on", 18)
    if k == 3:
        x = lerp(180, 320, seg(p, 0, .3)) - 230 * seg(p, .55, .95)
        traveller(x, "Pass: help", False if p > .3 else None, "bad", mood="sad" if p > .3 else "happy")
        c.box(396, lerp(60, 150, seg(p, .2, .35)), 14, 160, "bad", r=3)
    if k == 4:
        x = lerp(90, 468, seg(p, .15, .9))
        traveller(x, "Pass: v2", True, "good")


@scene("20", "The Wi-Fi is down again",
       ("The Wi-Fi drops. The helper notices", 2.8), ("It has seen this before: restart the router", 3.2),
       ("Check: is it back? Not this time", 3), ("One more try. The limit is two", 3.2),
       ("Still down, so it calls a person with its notes", 3.6))
def wifi(c, k, p):
    c.robot(90, 170, 34, mood="oh" if k == 0 else "flat" if k == 4 else "happy")
    busy = k in (1, 3) and .25 < p < .7
    c.box(250, 190, 150, 50, "accent", r=10)
    for i in range(4):
        c.dot(278 + i * 31, 215, 6, "sun" if busy and int(p * 20) % 4 == i else "bad")
    c.line([(270, 190), (258, 150)], "accent", 5)
    c.line([(380, 190), (392, 150)], "accent", 5)
    for r in (16, 32, 48):
        c.d.arc([(325 - r) * 2, (160 - r) * 2, (325 + r) * 2, (160 + r) * 2], 225, 315, c.c("sun" if busy else "line"), 10)
    if not busy:
        c.cross(325, 128, 14)
    if k in (1, 3) and p < .7:
        c.arrow(140, 215, lerp(150, 242, seg(p, 0, .25)), 215, "warm", 5, 13)
        c.text(192, 242 + 8, "restart", 19, "warm")
    if k == 2:
        c.glass(325, 205, 30)
    tries = 0 if k < 1 or (k == 1 and p < .7) else 1 if k < 3 or (k == 3 and p < .7) else 2
    c.text(250, 286, "Tries", 20, "soft", "lm")
    for i in range(2):
        c.box(312 + i * 42, 270, 32, 32, "warm" if i < tries else "tint", "line", 6)
        if i < tries:
            c.text(328 + i * 42, 286, str(i + 1), 19, "on")
    if k == 4:
        c.person(560, 110, 28, "warm", "happy")
        a = seg(p, .05, .5)
        if a < 1:
            c.page(lerp(140, 520, a), 260 - 90 * a, 30, 38, "sun", "dark", 3)
        else:
            c.card(530, 242, 200, 92, "Restarted twice\nStill down\nSince 9:42", "sun", "dark", 19)


@scene("21", "Where shall we eat?",
       ("Four friends, three loud opinions", 2.8), ("First agree what matters", 3.2),
       ("Then score each place against it", 3.8), ("Pick one, and write down why", 3.4),
       ("Everyone knows the plan, and when to rethink it", 3.4))
def dinner(c, k, p):
    if k == 0:
        for i, (s, m) in enumerate((("Curry!", "happy"), ("Sushi!", "oh"), ("Burgers!", "happy"), ("...", "flat"))):
            x = 90 + i * 153
            c.person(x, 200 + (3 * math.sin(p * 25 + i) if i < 3 else 0), 32, ["warm", "accent", "good", "sun"][i], m)
            if p > i * .15:
                c.bubble(x, 104, 118, 44, s, (x, 158), 21)
        return
    if k < 4:
        crit = ["Vegan option", "Under £20", "Table at 7"]
        opts = [("Curry", (1, 1, 1)), ("Sushi", (1, 0, 1)), ("Burgers", (0, 1, 1))]
        for i, s in enumerate(crit):
            a = at(k, p, 1, .1 + i * .15, .3 + i * .15)
            if a > 0:
                c.card(100, 128 + i * 54, 170, 42, s, "accent", "on", 20)
        for j, (s, marks) in enumerate(opts):
            x = 260 + j * 138
            win = k == 3 and j == 0
            if win:
                c.box(x - 60, 56, 120, 232, None, "sun", 12, 5)
            c.text(x, 80, s, 21, "good" if win else "ink")
            for i, m in enumerate(marks):
                if k > 2 or (k == 2 and p > .05 + (i * 3 + j) * .075):
                    c.tick(x, 128 + i * 54, 13) if m else c.cross(x, 128 + i * 54, 11)
        if k == 3 and p > .3:
            c.text(320, 310, "Curry: the only place that suits everyone", 20, "good")
        return
    c.box(170, 54, 300, 266, "sun", r=8)
    for i, (s, size) in enumerate((("Decision", 24), ("Curry, 7:00, Friday", 20), ("Why: suits all four", 20), ("Lost: sushi, too dear", 20), ("Rethink if: more than 8", 20))):
        if p > i * .12:
            c.text(320, 88 + i * 50, s, size, "dark")
    for i, (x, y) in enumerate(((80, 110), (80, 230), (560, 110), (560, 230))):
        c.person(x, y, 25, ["warm", "accent", "good", "soft"][i])


@scene("kv", "Keep your notes",
       ("Every new word needs notes on all the words before", 3.2), ("No cache: write all the notes again each time", 4.4),
       ("With a cache: add one note, keep the rest", 4.4), ("The price: the notebook gets bigger", 3.4))
def notes(c, k, p):
    for name, x0, step in (("No cache", 26, 1), ("Cache", 326, 2)):
        c.text(x0, 62, name, 21, anchor="lm")
        done = 0 if k < step else 6 if k > step else min(6, p / .85 * 6)
        count = 0
        for r in range(6):
            if r >= math.ceil(done) and done < 6:
                for j in range(r + 1):
                    c.box(x0 + j * 40, 82 + r * 34, 34, 28, None, "line", 5, 1)
                continue
            for j in range(r + 1):
                part = done - r
                fresh = step == 1 or j == r
                on = part >= (j + 1) / (r + 1) or part >= 1 if step == 1 else True
                count += fresh and on
                c.box(x0 + j * 40, 82 + r * 34, 34, 28, ("warm" if fresh else "tint") if on else None, "line", 5, 1)
        if k >= step:
            c.text(x0, 304, f"{count} notes written", 21, "bad" if step == 1 else "good", "lm")
    if k == 0:
        c.text(538, 62, "one row per word", 18, "soft")
    if k == 3:
        g = seg(p, .05, .6)
        c.box(572, 82 + 198 * (1 - g), 52, 198 * g, "sun", r=6)
        if g == 1:
            c.text(598, 180, "kept", 18, "dark")


NODES = [(60, 102), (170, 140), (90, 230), (215, 285), (290, 90), (320, 215), (430, 145), (420, 290), (540, 90), (560, 225)]
EDGES = [(0, 1), (0, 2), (1, 2), (1, 4), (1, 5), (2, 3), (3, 5), (3, 7), (4, 6), (5, 6), (5, 7), (6, 8), (6, 9), (7, 9), (8, 9), (4, 8)]
PATH = [0, 1, 5, 7, 9]


@scene("graph", "Ask a neighbour",
       ("You want the house nearest the star", 3), ("Ask who lives closer, and walk there", 3),
       ("Ask again at each stop", 4), ("Nobody nearby is closer? You have arrived", 3.2),
       ("5 stops, not 10. In a big town the gap is huge", 3.4))
def neighbours(c, k, p):
    goal = (598, 268)
    for a, b in EDGES:
        c.line([NODES[a], NODES[b]], "line", 3)
    pos = [0, seg(p, .3, .8), 1 + 3 * min(1, p / .85), 4, 4][k]
    for i in range(4):
        t = min(1, max(0, pos - i))
        if t > 0:
            (x1, y1), (x2, y2) = NODES[PATH[i]], NODES[PATH[i + 1]]
            c.line([(x1, y1), (lerp(x1, x2, t), lerp(y1, y2, t))], "warm", 7)
    for i, (x, y) in enumerate(NODES):
        seen = i in PATH[:int(pos) + 1]
        c.poly([(x - 21, y - 8), (x, y - 25), (x + 21, y - 8)], "warm" if seen else "accent")
        c.box(x - 15, y - 9, 30, 24, "sun" if seen else "tint", "warm" if seen else "accent", 3)
    pts = [(goal[0] + (16 if i % 2 == 0 else 7) * math.sin(i * math.pi / 5), goal[1] - (16 if i % 2 == 0 else 7) * math.cos(i * math.pi / 5)) for i in range(10)]
    c.poly(pts, "bad")
    i = min(3, int(pos))
    t = pos - i
    (x1, y1), (x2, y2) = NODES[PATH[i]], NODES[PATH[i + 1]]
    c.person(lerp(x1, x2, t), lerp(y1, y2, t) - 38, 13, "good", "happy")


@scene("spec", "The keen assistant",
       ("A keen assistant drafts four words ahead", 3.4), ("The expert checks all four in one read", 3.4),
       ("Three are right. The fourth gets fixed", 3.4), ("Four words from one expert step, not four steps", 3.6))
def assistant(c, k, p):
    c.robot(70, 120, 22, "warm")
    c.text(70, 184, "Assistant", 18, "soft")
    c.robot(70, 238, 26)
    c.text(70, 308, "Expert", 18, "soft")
    words = ["over", "the", "lazy", "cat"]
    c.text(150, 74, "The fox jumps...", 21, "soft", "lm")
    for i, s in enumerate(words):
        x = 200 + i * 116
        if k > 0 or p > .1 + i * .13:
            c.card(x, 130, 104, 46, s, "sun", "dark", 21)
        if k >= 2:
            a = seg(p, .05 + i * .1, .25 + i * .1) if k == 2 else 1
            if a > 0:
                good = i < 3
                c.card(x, lerp(150, 240, a), 104, 46, s if good else "dog", "good" if good else "accent", "on", 21)
                if a == 1:
                    c.tick(x, 188, 11) if good else c.cross(x, 188, 10)
    if k == 1:
        x = lerp(146, 604, seg(p, .1, .7))
        c.box(142, 98, x - 142, 64, None, "accent", 8, 4)
        c.text(370, 240, "one read, four checks", 21, "accent")
    if k == 3:
        c.text(374, 302, "1 expert step = 4 words", 22, "good")
