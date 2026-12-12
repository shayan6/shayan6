#!/usr/bin/env python3
"""Pixel-room skin for github.com/shayan6.

Draws an original pixel-art room plus a live stats panel, and the matching
quest log, inventory, buttons and footer. Python standard library only, so the
GitHub Action can run it without installing anything.

  GITHUB_TOKEN=... python3 scripts/pixel_skin.py     # real data (the Action does this daily)
  REPOS=53 FOLLOWERS=7 python3 scripts/pixel_skin.py  # offline first render
  python3 scripts/pixel_skin.py --demo                # preview with sample data (not for committing)

Text is drawn from GNU Unifont bitmaps (dual licensed: SIL OFL 1.1 / GPLv2+ with font embedding exception).
"""
import json
import os
import random
import sys
import urllib.request
from datetime import date, datetime, timedelta
from xml.sax.saxutils import escape
from zoneinfo import ZoneInfo

# Unifont 8x16 bitmaps: char -> 'width:hex rows'
_G = {" ":"8:00000000000000000000000000000000", "!":"8:00000000080808080808080008080000", "\"":"8:00002222222200000000000000000000", "#":"8:000000001212127e24247e4848480000",
      "$":"8:00000000083e4948380e09493e080000", "%":"8:00000000314a4a340808162929460000", "&":"8:000000001c2222141829454246390000", "'":"8:00000808080800000000000000000000",
      "(":"8:00000004080810101010101008080400", ")":"8:00000020101008080808080810102000", "*":"8:00000000000008492a1c2a4908000000", "+":"8:0000000000000808087f080808000000",
      ",":"8:00000000000000000000000018080810", "-":"8:0000000000000000003c000000000000", ".":"8:00000000000000000000000018180000", "/":"8:00000000020204080810102040400000",
      "0":"8:00000000182442464a52624224180000", "1":"8:000000000818280808080808083e0000", "2":"8:000000003c4242020c102040407e0000", "3":"8:000000003c4242021c020242423c0000",
      "4":"8:00000000040c142444447e0404040000", "5":"8:000000007e4040407c020202423c0000", "6":"8:000000001c2040407c424242423c0000", "7":"8:000000007e0202040404080808080000",
      "8":"8:000000003c4242423c424242423c0000", "9":"8:000000003c4242423e02020204380000", ":":"8:00000000000018180000001818000000", ";":"8:00000000000018180000001808081000",
      "<":"8:00000000000204081020100804020000", "=":"8:000000000000007e0000007e00000000", ">":"8:00000000004020100804081020400000", "?":"8:000000003c4242020408080008080000",
      "@":"8:000000001c224a565252524e201e0000", "A":"8:0000000018242442427e424242420000", "B":"8:000000007c4242427c424242427c0000", "C":"8:000000003c42424040404042423c0000",
      "D":"8:00000000784442424242424244780000", "E":"8:000000007e4040407c404040407e0000", "F":"8:000000007e4040407c40404040400000", "G":"8:000000003c424240404e4242463a0000",
      "H":"8:00000000424242427e42424242420000", "I":"8:000000003e08080808080808083e0000", "J":"8:000000001f0404040404044444380000", "K":"8:00000000424448506060504844420000",
      "L":"8:000000004040404040404040407e0000", "M":"8:00000000424266665a5a424242420000", "N":"8:0000000042626252524a4a4646420000", "O":"8:000000003c42424242424242423c0000",
      "P":"8:000000007c4242427c40404040400000", "Q":"8:000000003c4242424242425a663c0300", "R":"8:000000007c4242427c48444442420000", "S":"8:000000003c424240300c0242423c0000",
      "T":"8:000000007f0808080808080808080000", "U":"8:000000004242424242424242423c0000", "V":"8:00000000414141222222141408080000", "W":"8:00000000424242425a5a666642420000",
      "X":"8:00000000424224241818242442420000", "Y":"8:00000000414122221408080808080000", "Z":"8:000000007e02020408102040407e0000", "[":"8:0000000e080808080808080808080e00",
      "\\":"8:00000000404020101008080402020000", "]":"8:00000070101010101010101010107000", "^":"8:00001824420000000000000000000000", "_":"8:00000000000000000000000000007f00",
      "`":"8:00201008000000000000000000000000", "a":"8:0000000000003c42023e4242463a0000", "b":"8:0000004040405c6242424242625c0000", "c":"8:0000000000003c4240404040423c0000",
      "d":"8:0000000202023a4642424242463a0000", "e":"8:0000000000003c42427e4040423c0000", "f":"8:0000000c1010107c1010101010100000", "g":"8:0000000000023a44444438203c42423c",
      "h":"8:0000004040405c624242424242420000", "i":"8:000000080800180808080808083e0000", "j":"8:0000000404000c040404040404044830", "k":"8:00000040404044485060504844420000",
      "l":"8:000000180808080808080808083e0000", "m":"8:00000000000076494949494949490000", "n":"8:0000000000005c624242424242420000", "o":"8:0000000000003c4242424242423c0000",
      "p":"8:0000000000005c6242424242625c4040", "q":"8:0000000000003a4642424242463a0202", "r":"8:0000000000005c624240404040400000", "s":"8:0000000000003c4240300c02423c0000",
      "t":"8:000000001010107c10101010100c0000", "u":"8:000000000000424242424242463a0000", "v":"8:00000000000042424224242418180000", "w":"8:00000000000041494949494949360000",
      "x":"8:00000000000042422418182442420000", "y":"8:0000000000004242424242261a02023c", "z":"8:0000000000007e0204081020407e0000", "{":"8:0000000c10100808102010080810100c",
      "|":"8:00000808080808080808080808080808", "}":"8:00000030080810100804081010080830", "~":"8:00000031494600000000000000000000", "·":"8:00000000000000001818000000000000",
      "–":"8:0000000000000000007e000000000000", "—":"8:000000000000000000ff000000000000", "’":"8:00001808081000000000000000000000", "…":"8:00000000000000000000000049490000",
      "→":"8:000000000000000804fe040800000000", "★":"16:0000010001000380038007c07ffe3ff81ff00fe007c00fe01ef0183020080000", "●":"8:00000000001c3e7f7f7f3e1c00000000"}

TINY = {
    "0": ["111", "101", "101", "101", "111"], "1": ["010", "110", "010", "010", "111"],
    "2": ["111", "001", "111", "100", "111"], "3": ["111", "001", "111", "001", "111"],
    "4": ["101", "101", "111", "001", "001"], "5": ["111", "100", "111", "001", "111"],
    "6": ["111", "100", "111", "101", "111"], "7": ["111", "001", "010", "010", "010"],
    "8": ["111", "101", "111", "101", "111"], "9": ["111", "101", "111", "001", "111"],
    "A": ["010", "101", "111", "101", "101"], "B": ["110", "101", "110", "101", "110"],
    "C": ["011", "100", "100", "100", "011"], "D": ["110", "101", "101", "101", "110"],
    "E": ["111", "100", "110", "100", "111"], "F": ["111", "100", "110", "100", "100"],
    "G": ["011", "100", "101", "101", "011"], "J": ["001", "001", "001", "101", "010"],
    "L": ["100", "100", "100", "100", "111"], "M": ["101", "111", "111", "101", "101"],
    "N": ["110", "101", "101", "101", "101"], "O": ["010", "101", "101", "101", "010"],
    "P": ["110", "101", "110", "100", "100"], "R": ["110", "101", "110", "101", "101"],
    "S": ["011", "100", "010", "001", "110"], "T": ["111", "010", "010", "010", "010"],
    "U": ["101", "101", "101", "101", "111"], "V": ["101", "101", "101", "101", "010"],
    "Y": ["101", "101", "010", "010", "010"],
}


def _decode(v):
    w, hexrows = v.split(":")
    w = int(w)
    n = 2 if w <= 8 else 4
    return w, [int(hexrows[i:i + n], 16) for i in range(0, len(hexrows), n)]


GLYPHS = {k: _decode(v) for k, v in _G.items()}

# ----------------------------------------------------------------------------- config
LOGIN = os.environ.get("GH_LOGIN", "shayan6")
TZ = ZoneInfo("Europe/Tallinn")
HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.environ.get("SKIN_OUT", os.path.join(HERE, "..", "assets"))
CAREER_START = date(2018, 4, 1)

# palette
BG, PANEL, EDGE = "#0f1324", "#161c33", "#2c355a"
CREAM, MUTED, DIM = "#f2ead8", "#8e98b8", "#5b6487"
TEAL, GOLD, PINK, BLUE, RED = "#5ee0c0", "#f2c14e", "#ff7aa2", "#6cb6ff", "#e0524a"
LEVELS = ["#1f2640", "#0e4429", "#006d32", "#26a641", "#39d353"]
LEVEL_INDEX = {"NONE": 0, "FIRST_QUARTILE": 1, "SECOND_QUARTILE": 2, "THIRD_QUARTILE": 3, "FOURTH_QUARTILE": 4}


# ----------------------------------------------------------------------------- pixel buffer
class Pix:
    """A sparse pixel buffer that serialises to one SVG path per colour."""

    def __init__(self):
        self.px = {}
        self.glyphs = []  # (x, y, char, colour, scale)

    def set(self, x, y, c):
        if c is None:
            self.px.pop((x, y), None)
        else:
            self.px[(x, y)] = c

    def get(self, x, y):
        return self.px.get((x, y))

    def rect(self, x, y, w, h, c):
        for yy in range(y, y + h):
            for xx in range(x, x + w):
                self.set(xx, yy, c)

    def hline(self, x0, x1, y, c):
        self.rect(x0, y, x1 - x0 + 1, 1, c)

    def vline(self, x, y0, y1, c):
        self.rect(x, y0, 1, y1 - y0 + 1, c)

    def sprite(self, x, y, rows, cmap):
        w = max(len(r) for r in rows)
        for j, row in enumerate(rows):
            assert len(row) == w, f"sprite row {j} is {len(row)} wide, expected {w}: {row!r}"
            for i, ch in enumerate(row):
                if ch in cmap:
                    self.set(x + i, y + j, cmap[ch])

    def paths(self, attrs=""):
        by_colour = {}
        for (x, y), c in self.px.items():
            by_colour.setdefault(c, []).append((y, x))
        out = []
        for c, pts in sorted(by_colour.items()):
            pts.sort()
            runs, i = [], 0
            while i < len(pts):
                y, x = pts[i]
                j = i
                while j + 1 < len(pts) and pts[j + 1] == (y, pts[j][1] + 1):
                    j += 1
                runs.append((x, j - i + 1, y))
                i = j + 1
            runs.sort()  # stack identical runs on consecutive rows into one rectangle
            d, k = [], 0
            while k < len(runs):
                x, w, y = runs[k]
                h = 1
                while k + h < len(runs) and runs[k + h] == (x, w, y + h):
                    h += 1
                d.append(f"M{x} {y}h{w}v{h}h-{w}z")
                k += h
            out.append(f'<path fill="{c}" d="{"".join(d)}"{attrs}/>')
        by_fill = {}
        for x, y, ch, c, sc in self.glyphs:
            ref = f"g{ord(ch)}"
            use = (f'<use href="#{ref}" x="{x}" y="{y}"/>' if sc == 1 else
                   f'<use href="#{ref}" transform="translate({x} {y}) scale({sc})"/>')
            by_fill.setdefault(c, []).append(use)
        out += [f'<g fill="{c}">{"".join(u)}</g>' for c, u in by_fill.items()]
        return "".join(out)


def text_width(s, scale=1, bold=False):
    return sum(GLYPHS.get(ch, GLYPHS["?"])[0] for ch in s) * scale + (1 if bold else 0)


def text(p, x, y, s, c, scale=1, bold=False):
    """Place Unifont text with its top-left at (x, y). Returns the advance."""
    cx = x
    for ch in s:
        if ch not in GLYPHS:
            ch = "?"
        w = GLYPHS[ch][0]
        if ch != " ":
            p.glyphs.append((cx, y, ch, c, scale))
            if bold:
                p.glyphs.append((cx + 1, y, ch, c, scale))
        cx += w * scale
    return cx - x


def glyph_defs(*pixes):
    used = sorted({g[2] for p in pixes for g in p.glyphs})
    out = []
    for ch in used:
        w, rows = GLYPHS[ch]
        d = []
        for ry, bits in enumerate(rows):
            rx = 0
            while rx < w:
                if bits >> (w - 1 - rx) & 1:
                    start = rx
                    while rx < w and bits >> (w - 1 - rx) & 1:
                        rx += 1
                    d.append(f"M{start} {ry}h{rx - start}v1h-{rx - start}z")
                else:
                    rx += 1
        out.append(f'<path id="g{ord(ch)}" d="{"".join(d)}"/>')
    return f"<defs>{''.join(out)}</defs>" if out else ""


def tiny(p, x, y, s, c, scale=1):
    for ch in s:
        rows = TINY[ch]
        for ry, row in enumerate(rows):
            for rx, bit in enumerate(row):
                if bit == "1":
                    p.rect(x + rx * scale, y + ry * scale, scale, scale, c)
        x += 4 * scale


def frame(p, x, y, w, h, fill, edge, step=4):
    """Panel with stepped (pixel) corners and a 2px edge."""
    for yy in range(y, y + h):
        inset = 0
        d = min(yy - y, y + h - 1 - yy)
        if d < step:
            inset = step - d
        p.hline(x + inset, x + w - 1 - inset, yy, edge)
    for yy in range(y + 2, y + h - 2):
        d = min(yy - y - 2, y + h - 3 - yy)
        inset = step - d if d < step else 0
        p.hline(x + 2 + inset, x + w - 3 - inset, yy, fill)


def svg_doc(w, h, title, desc, body, css="", pixes=()):
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}" '
            f'role="img" aria-labelledby="t d" shape-rendering="crispEdges">'
            f"<title id=\"t\">{escape(title)}</title><desc id=\"d\">{escape(desc)}</desc>"
            f"<style>{css}@media (prefers-reduced-motion:reduce){{*{{animation:none!important}}}}</style>"
            f"{glyph_defs(*pixes)}{body}</svg>")


def save(name, data):
    os.makedirs(OUT, exist_ok=True)
    path = os.path.join(OUT, name)
    old = open(path).read() if os.path.exists(path) else None
    if old != data:
        with open(path, "w") as f:
            f.write(data)
    print(f"{name}: {len(data) / 1024:.1f} KB{' (unchanged)' if old == data else ''}")


def blend(c1, c2, t):
    a = [int(c1[i:i + 2], 16) for i in (1, 3, 5)]
    b = [int(c2[i:i + 2], 16) for i in (1, 3, 5)]
    return "#" + "".join(f"{round(x + (y - x) * t):02x}" for x, y in zip(a, b))


# ----------------------------------------------------------------------------- GitHub data
def fetch_github():
    token = os.environ.get("GITHUB_TOKEN")
    if not token:
        return None
    q = """query($login:String!){user(login:$login){
      followers{totalCount}
      repositories(ownerAffiliations:OWNER,privacy:PUBLIC){totalCount}
      contributionsCollection{contributionCalendar{totalContributions
        weeks{contributionDays{date contributionCount contributionLevel}}}}}}"""
    req = urllib.request.Request(
        "https://api.github.com/graphql",
        data=json.dumps({"query": q, "variables": {"login": LOGIN}}).encode(),
        headers={"Authorization": f"bearer {token}", "User-Agent": "pixel-room", "Content-Type": "application/json"})
    with urllib.request.urlopen(req, timeout=30) as r:
        res = json.load(r)
    if "errors" in res:
        raise RuntimeError(res["errors"])
    u = res["data"]["user"]
    cal = u["contributionsCollection"]["contributionCalendar"]
    days = [d for w in cal["weeks"] for d in w["contributionDays"]]
    return {
        "contributions": cal["totalContributions"],
        "repos": u["repositories"]["totalCount"],
        "followers": u["followers"]["totalCount"],
        "days": [(d["date"], LEVEL_INDEX.get(d["contributionLevel"], 0)) for d in days],
    }


# ----------------------------------------------------------------------------- the room
RW, RH, S = 134, 96, 4          # room grid and scale
WALL, WALL2, WALL3 = "#1e2440", "#222a49", "#181d35"
WOOD, WOOD_HI, WOOD_LO, WOOD_DK = "#8a5a3b", "#a8714a", "#6b4329", "#4a2e1d"
SKY = ["#131b46", "#19235a", "#202b66", "#2a3170", "#3b3575", "#553a78"]
CITY_FAR, CITY = "#141a3d", "#070a1a"
LIT, LIT2 = "#ffcf6e", "#f4a25b"


def draw_room(now):
    base, anim = Pix(), []
    rnd = random.Random(6)

    # wall with faint wallpaper stripes, baseboard and floor
    base.rect(0, 0, RW, 80, WALL)
    for x in range(3, RW, 8):
        base.vline(x, 0, 77, WALL2)
    base.rect(0, 78, RW, 2, "#151a30")
    for y in range(80, RH):
        base.hline(0, RW - 1, y, "#3a2a22" if (y // 4) % 2 == 0 else "#402e25")
    for y in range(83, RH, 4):
        base.hline(0, RW - 1, y, "#2b1f19")
    for y in range(80, RH, 4):
        off = 0 if (y // 4) % 2 == 0 else 11
        for x in range(off, RW, 22):
            base.vline(x, y, min(y + 2, RH - 1), "#2b1f19")
    # rug
    for y in range(85, 94):
        half = 34 - abs(89 - y) * 2
        base.hline(67 - half, 67 + half, y, "#5c3343")
        if y in (86, 92):
            base.hline(67 - half + 3, 67 + half - 3, y, "#7a4a5a")

    # ---- window
    wx0, wy0, wx1, wy1 = 20, 5, 114, 50
    gx0, gy0, gx1, gy1 = wx0 + 2, wy0 + 2, wx1 - 2, wy1 - 1
    for y in range(gy0, gy1 + 1):
        t = (y - gy0) / (gy1 - gy0) * (len(SKY) - 1)
        lo = int(t)
        hi = min(lo + 1, len(SKY) - 1)
        frac = t - lo
        for x in range(gx0, gx1 + 1):
            if 0.42 < frac < 0.72:  # one checkerboard row between bands
                base.set(x, y, SKY[hi] if (x + y) % 2 else SKY[lo])
            else:
                base.set(x, y, SKY[hi] if frac >= 0.72 else SKY[lo])
    # moon + stars
    for y in range(-4, 5):
        for x in range(-4, 5):
            if x * x + y * y <= 17:
                base.set(98 + x, 14 + y, "#f3e9c6")
    for x, y in [(96, 12), (99, 16), (100, 13)]:
        base.set(x, y, "#d8ccA3".lower())
    for x, y in [(101, 11), (102, 12)]:
        base.set(x, y, SKY[0])  # crescent bite
    stars = [(27, 9), (35, 15), (44, 8), (52, 13), (61, 9), (74, 7), (83, 12), (89, 8), (107, 10), (110, 18),
             (40, 20), (57, 18), (79, 19), (104, 22), (30, 23)]
    tw = [Pix(), Pix(), Pix()]
    for i, (x, y) in enumerate(stars):
        (tw[i % 3] if i % 2 == 0 else base).set(x, y, "#c9d4ff")
    for i, layer in enumerate(tw):
        anim.append((layer, f'class="tw" style="animation-delay:{-i * 1.3:.1f}s"'))

    # Tallinn skyline: far roofs
    far = [(22, 34), (30, 32), (38, 35), (46, 31), (54, 33), (62, 30), (70, 32), (80, 31), (90, 33), (98, 30),
           (106, 33), (114, 34)]
    for (xa, ya), (xb, yb) in zip(far, far[1:]):
        for x in range(xa, xb):
            ytop = ya + (yb - ya) * (x - xa) // (xb - xa)
            base.vline(x, ytop, gy1, CITY_FAR)

    def tower(x0, w, top, spire_top, colour=CITY, flag=False):
        base.rect(x0, top, w, gy1 - top + 1, colour)
        cx = x0 + w // 2
        if spire_top is not None:
            h = top - spire_top
            for k in range(h):
                half = max(0, (w // 2) * (h - k) // h)
                y = top - 1 - k
                base.hline(cx - half, cx + half - (1 - w % 2), y, colour)
        if flag:  # Estonian flag on Tall Hermann
            base.vline(cx, top - 8, top - 1, "#7d86a8")
            base.hline(cx + 1, cx + 5, top - 8, "#2b6fd1")
            base.hline(cx + 1, cx + 5, top - 7, "#000000")
            base.hline(cx + 1, cx + 5, top - 6, "#e8e8e8")

    # gabled old-town houses
    houses = [(22, 8, 36), (30, 7, 38), (48, 9, 37), (57, 8, 39), (75, 9, 38), (90, 8, 36), (99, 6, 39)]
    for x0, w, top in houses:
        base.rect(x0, top, w, gy1 - top + 1, CITY)
        for k in range(w // 2 + 1):
            base.hline(x0 + k, x0 + w - 1 - k, top - 1 - k, CITY)
    tower(27, 7, 24, 9)                 # St Olaf's church, tall needle spire
    tower(66, 6, 27, None, flag=True)   # Tall Hermann with the flag
    base.hline(65, 72, 27, CITY)
    tower(85, 5, 25, 15)                # Town Hall tower
    # Kiek in de Kök: round tower with conical roof
    base.rect(104, 30, 8, gy1 - 29, CITY)
    for k in range(6):
        base.hline(103 + k // 2 + 0, 112 - k // 2, 29 - k, "#3a1d2c")
    # lit windows, a few flicker
    flick = Pix()
    windows = [(24, 40), (33, 42), (29, 30), (51, 41), (59, 43), (68, 33), (68, 37), (78, 41), (87, 31),
               (93, 40), (101, 43), (107, 34), (107, 38), (25, 44), (55, 46), (95, 45), (111, 41)]
    for i, (x, y) in enumerate(windows):
        if y > gy1:
            continue
        c = LIT if i % 3 else LIT2
        (flick if i % 5 == 2 else base).set(x, y, c)
    anim.append((flick, 'class="flick"'))

    # frame + mullions + sill
    for y in range(wy0, wy1 + 1):
        for x in (wx0, wx0 + 1, wx1 - 1, wx1):
            base.set(x, y, WOOD_LO if x in (wx0, wx1) else WOOD)
    base.rect(wx0, wy0, wx1 - wx0 + 1, 2, WOOD)
    base.hline(wx0, wx1, wy0, WOOD_HI)
    base.rect(67, gy0, 2, gy1 - gy0 + 1, WOOD)
    base.rect(gx0, 27, gx1 - gx0 + 1, 2, WOOD)
    base.vline(67, gy0, gy1, WOOD_HI)
    base.hline(gx0, gx1, 27, WOOD_HI)
    base.rect(wx0 - 3, wy1 + 1, wx1 - wx0 + 7, 2, WOOD_HI)
    base.hline(wx0 - 3, wx1 + 3, wy1 + 3, WOOD_LO)

    # ---- left wall: shelf with books and trailing pothos
    base.rect(2, 17, 16, 2, WOOD)
    base.hline(2, 17, 19, WOOD_DK)
    books = [(3, 9, "#c0453a"), (5, 7, "#3a7bd5"), (7, 10, "#e0a23a"), (9, 8, "#5aa36b"), (11, 9, "#8a5cc2"),
             (14, 6, "#d9d4c7")]
    for x, h, c in books:
        base.rect(x, 17 - h, 2, h, c)
        base.hline(x, x + 1, 17 - h + 2, blend(c, "#ffffff", .35))
    base.rect(13, 13, 1, 4, "#5aa36b")  # leaning book
    for x, length in [(4, 9), (8, 14), (12, 7), (16, 11)]:
        for k in range(length):
            base.set(x + (1 if (k // 3) % 2 else 0), 20 + k, "#3f8f4f" if k % 2 else "#5fb36a")
    # lower shelf with a jar of coins (payments) and a cactus
    base.rect(2, 37, 16, 2, WOOD)
    base.hline(2, 17, 39, WOOD_DK)
    base.rect(4, 29, 7, 8, "#3c4a6b")
    base.rect(5, 30, 5, 7, "#2a3552")
    for x, y in [(5, 35), (7, 35), (9, 35), (6, 34), (8, 34), (5, 33), (7, 33), (9, 32), (6, 32), (8, 31)]:
        base.set(x, y, GOLD)
    base.hline(4, 10, 28, "#8a8fa3")
    base.rect(13, 31, 3, 6, "#4f9a5a")
    base.set(12, 33, "#4f9a5a")
    base.set(16, 32, "#4f9a5a")
    base.rect(12, 35, 5, 2, "#b5603b")

    # ---- right wall: calendar showing the day the room was last synced
    base.rect(119, 9, 14, 16, "#e9e4d8")
    base.rect(119, 9, 14, 6, "#c0453a")
    base.hline(119, 132, 25, "#b9b2a3")
    base.set(122, 8, "#2b2f45")
    base.set(129, 8, "#2b2f45")
    tiny(base, 120, 10, now.strftime("%b").upper(), "#ffffff")
    day = f"{now.day}"
    tiny(base, 126 - len(day) * 2, 17, day, "#2b2f45")
    tiny(base, 126 - len(day) * 2 + 1, 17, day, "#2b2f45")  # faux bold
    # small shelf with a speaker and headphones
    base.rect(117, 39, 16, 2, WOOD)
    base.hline(117, 132, 41, WOOD_DK)
    base.rect(119, 32, 5, 7, "#2b2f45")
    base.set(121, 34, "#5b6487")
    base.rect(120, 36, 3, 2, "#5b6487")
    base.hline(126, 130, 33, "#3a3f5a")
    base.vline(126, 34, 37, "#3a3f5a")
    base.vline(130, 34, 37, "#3a3f5a")
    base.rect(125, 36, 2, 3, PINK)
    base.rect(130, 36, 2, 3, PINK)

    # ---- desk
    base.rect(8, 60, 120, 3, WOOD)
    base.hline(8, 127, 60, WOOD_HI)
    base.rect(8, 63, 120, 3, WOOD_LO)
    base.hline(8, 127, 66, WOOD_DK)
    for x in (11, 12, 13):
        base.vline(x, 67, 86, WOOD_LO if x != 11 else WOOD)
    base.rect(100, 67, 26, 19, WOOD_LO)
    base.rect(101, 68, 24, 8, WOOD)
    base.rect(101, 77, 24, 8, WOOD)
    base.hline(101, 124, 68, WOOD_HI)
    base.hline(101, 124, 77, WOOD_HI)
    base.rect(111, 71, 4, 1, GOLD)
    base.rect(111, 80, 4, 1, GOLD)
    base.hline(100, 125, 86, WOOD_DK)

    # desk lamp (left)
    base.rect(10, 58, 9, 2, "#2b2f45")
    base.hline(11, 17, 58, "#3a3f5a")
    base.vline(14, 49, 57, "#4a5070")
    base.set(14, 48, "#8e98b8")
    for k in range(5):
        base.set(15 + k, 47 - k, "#4a5070")
    for y, x0, x1 in [(40, 19, 21), (41, 18, 23), (42, 19, 25), (43, 20, 26)]:
        base.hline(x0, x1, y, "#e07a3c")
    base.hline(19, 21, 40, "#f29a5a")
    base.hline(21, 25, 44, "#fff2c2")

    # mug with steam
    base.rect(30, 55, 5, 5, "#d9d4c7")
    base.hline(30, 34, 55, "#f2ede2")
    base.rect(35, 56, 1, 3, "#d9d4c7")
    base.hline(31, 33, 56, "#5b3a29")
    steam = [Pix(), Pix(), Pix()]
    for i, layer in enumerate(steam):
        for k in range(3):
            layer.set(31 + (k + i) % 2 * 2, 53 - i * 2 - k, "#c5ccdf")
        anim.append((layer, f'class="steam" style="animation-delay:{-i * 0.6:.1f}s"'))

    # monitors
    def monitor(x0, y0, w, h):
        base.rect(x0, y0, w, h, "#23262f")
        base.hline(x0, x0 + w - 1, y0, "#353946")
        cx = x0 + w // 2
        base.rect(cx - 1, y0 + h, 3, 59 - (y0 + h) + 1, "#2b2f3a")
        base.rect(cx - 5, 59, 11, 1, "#353946")
        return x0 + 2, y0 + 2, x0 + w - 3, y0 + h - 3

    lx0, ly0, lx1, ly1 = monitor(38, 35, 29, 21)
    base.rect(lx0, ly0, lx1 - lx0 + 1, ly1 - ly0 + 1, "#0c1f24")
    code = [(0, [(4, PINK), (6, BLUE)]), (2, [(3, TEAL), (8, CREAM)]), (2, [(5, GOLD), (4, CREAM), (3, TEAL)]),
            (4, [(7, CREAM), (5, BLUE)]), (2, [(2, PINK)]), (0, [(3, PINK), (9, TEAL)]),
            (2, [(6, BLUE), (5, GOLD)])]
    y = ly0 + 1
    for indent, segs in code:
        x = lx0 + 1 + indent
        for w, c in segs:
            base.hline(x, min(x + w - 1, lx1 - 1), y, c)
            x += w + 1
        y += 2
    typing = []  # last line types itself out, then the cursor blinks
    x = lx0 + 3
    for i, (w, c) in enumerate([(4, GOLD), (3, CREAM), (5, TEAL), (2, PINK)]):
        layer = Pix()
        layer.hline(x, x + w - 1, y, c)
        typing.append(layer)
        x += w + 1
    for i, layer in enumerate(typing):
        anim.append((layer, f'class="type{i}"'))
    cursor = Pix()
    cursor.rect(lx0 + 3, y - 1, 1, 3, CREAM)
    anim.append((cursor, 'class="blink"'))

    rx0, ry0, rx1, ry1 = monitor(70, 33, 31, 23)
    base.rect(rx0, ry0, rx1 - rx0 + 1, ry1 - ry0 + 1, "#0f1a2e")
    base.hline(rx0 + 1, rx0 + 6, ry0 + 1, MUTED)
    base.hline(rx1 - 5, rx1 - 1, ry0 + 1, TEAL)
    heights = [5, 7, 6, 9, 8, 11, 10, 13]
    for i, h in enumerate(heights):
        bx = rx0 + 2 + i * 3
        base.rect(bx, ry1 - h, 2, h, TEAL if i % 2 else "#3ab89a")
    base.hline(rx0 + 1, rx1 - 1, ry1, "#2c355a")
    nbx = rx0 + 2 + len(heights) * 3
    for k, h in enumerate((4, 9, 14)):  # the newest bar settles in three frames
        layer = Pix()
        layer.rect(nbx, ry1 - h, 2, h, GOLD)
        anim.append((layer, f'class="bar{k}"'))

    # ---- cat asleep on the desk (right), tail flicks over the edge
    cat = [
        "...............G..G.",
        "..............GGGGGG",
        "...GGGgGGGgGG.GgGgGG",
        "..GGGGgGGGgGGGgGGGpG",
        ".GGGgGGGgGGGgGGGGGGG",
        "GGGGgGGGgGGGgGGGGGGW",
        "GGGGGGGGGGGGGGGGGWW.",
        ".WWG........GGWW....",
    ]
    base.sprite(101, 52, cat, {"G": "#8d8f9a", "g": "#6c6e78", "p": "#e7a0a8", "W": "#d9dbe3"})
    tail_a, tail_b = Pix(), Pix()
    for k, (dx, dy) in enumerate([(0, 0), (-1, 1), (-1, 2), (-1, 3), (-1, 4), (0, 5), (1, 6)]):
        tail_a.set(101 + dx, 58 + dy, "#8d8f9a" if k % 2 else "#6c6e78")
    for k, (dx, dy) in enumerate([(0, 0), (-1, 1), (-1, 2), (-2, 3), (-3, 4), (-4, 4), (-5, 3)]):
        tail_b.set(101 + dx, 58 + dy, "#8d8f9a" if k % 2 else "#6c6e78")
    anim.append((tail_a, 'class="tailA"'))
    anim.append((tail_b, 'class="tailB" opacity="0"'))

    # ---- chair and the developer (seen from behind)
    chair = "#2a2e44"
    base.rect(56, 76, 26, 3, "#22263a")
    base.rect(68, 79, 3, 6, "#555a70")
    base.hline(57, 81, 85, "#3a3f5a")
    for x in (57, 63, 75, 81):
        base.rect(x, 86, 2, 1, "#15182a")
    person = [
        "...........HHHHH...........",
        ".........HHHHHHHHH.........",
        "........HHHhHHHHHHH........",
        ".......HHHhHHHHHHHHH.......",
        ".......HHHHHHHHhHHHH.......",
        ".......HHHHHHHHHHHHH.......",
        "......sHHHHHHHHHHHHHs......",
        "......sHHHHHHHHHHHHHs......",
        ".......HHHHHHHHHHHHH.......",
        ".......hHHHHHHHHHHHh.......",
        "........hHHHHHHHHHh........",
        "..........sssssss..........",
        "..........kkkkkkk..........",
        ".......ooccCCCCCccoo.......",
        ".....ooooocCCCCCcooooo.....",
        "...ooooooooccccc00ooooooo..",
        "..ooooooooooooooo0oooooooo.",
        ".oooooooooooooooo0ooooooooo",
        "Ooooooooooooooooo0ooooooooO",
        "OOoooooooooooooo00oooooooOO",
        "OOOooooooooooooo0oooooooOOO",
    ]
    for j, row in enumerate(person):
        person[j] = row.ljust(27, ".")[:27]
    base.sprite(55, 40, person, {
        "H": "#1b1411", "h": "#3a2a22", "s": "#b9774f", "k": "#8f5a3a",
        "o": "#2f6f73", "O": "#24575b", "c": "#3a8287", "C": "#1f4a4d", "0": "#24575b"})
    # rim light from the screens on the hair
    for x, y in [(62, 43), (63, 42), (64, 41), (66, 40), (75, 42), (76, 44)]:
        base.set(x, y, "#2b4a52")
    # chair back covers the lower torso
    for y in range(61, 76):
        inset = 2 if y == 61 else (1 if y == 62 else 0)
        base.hline(57 + inset, 81 - inset, y, chair)
    base.hline(59, 79, 61, "#3a3f5a")
    for y in range(64, 74, 3):
        base.hline(61, 77, y, "#30354d")

    # warm lamp light: a pool on the desk and a soft halo on the wall
    for y in range(34, 63):
        for x in range(4, 46):
            c = base.get(x, y)
            if not c:
                continue
            if y >= 60:
                d = ((x - 25) / 15) ** 2 + ((y - 61) / 2.2) ** 2
                if d < 1:
                    base.set(x, y, blend(c, "#ffd59a", 0.38 * (1 - d)))
            elif c in (WALL, WALL2):
                d = ((x - 23) / 11) ** 2 + ((y - 45) / 9) ** 2
                if d < 1:
                    base.set(x, y, blend(c, "#ffd59a", 0.10 + 0.08 * (1 - d)))
    return base, anim


ROOM_CSS = (
    "@keyframes tw{0%,100%{opacity:1}50%{opacity:.15}}.tw{animation:tw 3.9s steps(2) infinite}"
    "@keyframes flick{0%,100%{opacity:1}40%{opacity:1}45%{opacity:0}70%{opacity:0}75%{opacity:1}}"
    ".flick{animation:flick 9s steps(1) infinite}"
    "@keyframes steam{0%{opacity:0;transform:translateY(2px)}30%{opacity:.9}100%{opacity:0;transform:translateY(-3px)}}"
    ".steam{animation:steam 1.8s steps(4) infinite}"
    "@keyframes blink{0%,49%{opacity:1}50%,100%{opacity:0}}.blink{animation:blink 1.1s steps(1) infinite}"
    + "".join(f"@keyframes type{i}{{0%,{8 + i * 12}%{{opacity:0}}{9 + i * 12}%,92%{{opacity:1}}93%,100%{{opacity:0}}}}"
              f".type{i}{{animation:type{i} 7s steps(1) infinite}}" for i in range(4))
    + "@keyframes bar0{0%,32%{opacity:1}33%,100%{opacity:0}}.bar0{animation:bar0 6s steps(1) infinite}"
    "@keyframes bar1{0%,32%{opacity:0}33%,65%{opacity:1}66%,100%{opacity:0}}.bar1{animation:bar1 6s steps(1) infinite}"
    "@keyframes bar2{0%,65%{opacity:0}66%,100%{opacity:1}}.bar2{animation:bar2 6s steps(1) infinite}"
    "@keyframes tailA{0%,70%{opacity:1}71%,88%{opacity:0}89%,100%{opacity:1}}.tailA{animation:tailA 5s steps(1) infinite}"
    "@keyframes tailB{0%,70%{opacity:0}71%,88%{opacity:1}89%,100%{opacity:0}}.tailB{animation:tailB 5s steps(1) infinite}"
)


# ----------------------------------------------------------------------------- icons for the panel (8x8)
ICONS = {
    "star": ["...#....", "...#....", "..###...", "#######.", ".#####..", "..###...", ".##.##..", "##...##."],
    "repo": [".######.", ".#....#.", ".#.##.#.", ".#....#.", ".#.##.#.", ".#....#.", ".######.", "..#..#.."],
    "people": ["..##....", ".####.#.", ".#######", "..##.###", ".####.#.", "######..", "######..", "........"],
    "pin": ["..####..", ".##..##.", ".##..##.", "..####..", "..####..", "...##...", "...##...", "........"],
    "coin": ["..####..", ".#....#.", "#..##..#", "#.#....#", "#.#....#", "#..##..#", ".#....#.", "..####.."],
}


def icon(p, x, y, name, c, scale=2):
    for j, row in enumerate(ICONS[name]):
        for i, ch in enumerate(row):
            if ch == "#":
                p.rect(x + i * scale, y + j * scale, scale, scale, c)


def career_level(today):
    months = (today.year - CAREER_START.year) * 12 + today.month - CAREER_START.month
    return months // 12, months % 12, months


def build_hero(now, data):
    W, H = 880, 416
    p = Pix()
    frame(p, 0, 0, W, H, BG, EDGE, step=6)
    base, anim = draw_room(now)
    ox, oy = 16, 16
    # panel
    px0, py0, pw, ph = 568, 16, 296, 384
    frame(p, px0, py0, pw, ph, PANEL, EDGE)
    x = px0 + 16
    text(p, x, py0 + 12, "SHAYAN SHAIKH", CREAM, scale=2)
    years, rem, months = career_level(now.date())
    badge = f"LV {years}"
    bw = text_width(badge) + 10
    p.rect(x, py0 + 50, bw, 20, GOLD)
    text(p, x + 5, py0 + 52, badge, BG)
    text(p, x + bw + 8, py0 + 52, "Senior software engineer", MUTED)
    # XP bar: progress through the current year of experience
    by = py0 + 80
    bar_w = pw - 32
    p.rect(x, by, bar_w, 10, "#0c1022")
    fill = max(2, round((bar_w - 4) * rem / 12))
    p.rect(x + 2, by + 2, fill, 6, TEAL)
    for k in range(1, 12):
        p.vline(x + 2 + round((bar_w - 4) * k / 12), by + 2, by + 7, "#0c1022")
    text(p, x, by + 13, f"XP to LV {years + 1}", DIM)
    pct = f"{rem}/12 months"
    text(p, x + bar_w - text_width(pct), by + 13, pct, DIM)
    p.hline(x, x + bar_w - 1, py0 + 122, EDGE)
    # stats
    contributions = f"{data['contributions']:,}" if data.get("contributions") is not None else "--"
    lines = [
        ("star", GOLD, contributions, " contributions, past year"),
        ("repo", BLUE, f"{data['repos']}", " public repositories"),
        ("people", PINK, f"{data['followers']}", " followers"),
        ("pin", TEAL, "Tallinn", ", Estonia"),
        ("coin", GOLD, "Wallets", " and payments, Coolbet"),
    ]
    for i, (ic, c, strong, rest) in enumerate(lines):
        ly = py0 + 132 + i * 20
        icon(p, x, ly + 1, ic, c)
        adv = text(p, x + 22, ly, strong, CREAM)
        text(p, x + 22 + adv, ly, rest, MUTED)
    # contribution grid: last 24 weeks
    gy = py0 + 238
    weeks = 24
    days = data.get("days") or []
    text(p, x, gy, "Past 24 weeks", MUTED)
    gy += 20
    if days:
        last = date.fromisoformat(days[-1][0])
        partial = (last.weekday() + 1) % 7 + 1  # days in the current Sunday-based week
        cells = days[max(0, len(days) - partial - (weeks - 1) * 7):]
        for idx, cell in enumerate(cells):
            col, row = divmod(idx, 7)
            p.rect(x + col * 11, gy + row * 11, 9, 9, LEVELS[cell[1]])
    else:
        for col in range(weeks):
            for row in range(7):
                p.rect(x + col * 11, gy + row * 11, 9, 9, "#1a2038")
        msg = "Syncs after the first run"
        tw_ = text_width(msg) + 12
        p.rect(x + (bar_w - tw_) // 2, gy + 29, tw_, 20, PANEL)
        text(p, x + (bar_w - tw_) // 2 + 6, gy + 31, msg, MUTED)
    ly = gy + 84
    text(p, x, ly, f"Synced {now.day} {now.strftime('%b')}", DIM)
    lx = x + bar_w - (text_width("Less") + 5 * 11 + text_width("More") + 12)
    adv = text(p, lx, ly, "Less", DIM)
    for k, c in enumerate(LEVELS):
        p.rect(lx + adv + 6 + k * 11, ly + 4, 9, 9, c)
    text(p, lx + adv + 12 + 5 * 11, ly, "More", DIM)

    room = (f'<g transform="translate({ox} {oy}) scale({S})">{base.paths()}'
            + "".join(f"<g {attrs}>{layer.paths()}</g>" for layer, attrs in anim) + "</g>")
    # stepped corners for the room window
    corners = Pix()
    rw, rh = RW * S, RH * S
    for k in range(2):
        ww = (2 - k) * 4
        for cx, cy in [(ox, oy + k * 4), (ox + rw - ww, oy + k * 4), (ox, oy + rh - (k + 1) * 4),
                       (ox + rw - ww, oy + rh - (k + 1) * 4)]:
            corners.rect(cx, cy, ww, 4, BG)
    body = p.paths() + room + corners.paths()
    desc = (f"Pixel-art room: a developer at a desk with two monitors, a sleeping cat, and the Tallinn skyline "
            f"at night through the window. {contributions} contributions in the past year, {data['repos']} public "
            f"repositories, {data['followers']} followers. Level {years}: {years} years of experience.")
    return svg_doc(W, H, "Shayan Shaikh, senior software engineer", desc, body, ROOM_CSS, pixes=(p,))


# ----------------------------------------------------------------------------- buttons
def build_button(label, accent):
    w, h = 132, 40
    p = Pix()
    frame(p, 0, 0, w, h, PANEL, EDGE, step=4)
    p.hline(6, w - 7, 2, "#252d4d")
    p.rect(8, 17, 6, 6, accent)
    tw_ = text_width(label)
    text(p, 20 + (w - 28 - tw_) // 2, 12, label, CREAM)
    p.hline(6, w - 7, h - 3, "#0b0f1d")
    return svg_doc(w, h, label, f"{label} link", p.paths(), pixes=(p,))


# ----------------------------------------------------------------------------- quest log
QUESTS = [
    dict(start=date(2022, 8, 1), end=None, company="Coolbet", role="Senior software engineer", city="Tallinn",
         text="Wallets, bonuses, wagering tools, autopayout, reconciliation and payments for 200+ "
              "providers in 15+ markets, with Redis, Kafka and Elasticsearch. Split bonus and real-money balances.",
         loot="2-3M", loot_label="users migrated", colour=TEAL),
    dict(start=date(2021, 9, 1), end=date(2022, 7, 31), company="Folio3 Software", role="Senior software engineer",
         city="Karachi", text="Led a team of five on Amazon, Salesforce, Shopify, WooCommerce and eBay "
                              "integrations. Moved 300K+ users and their transactions to the cloud.",
         loot="300K+", loot_label="users migrated", colour=BLUE),
    dict(start=date(2019, 12, 1), end=date(2021, 8, 31), company="Techify Algorithm Technologies", role="Software engineer",
         city="Dubai", text="Delivered live projects in React, Vue and PHP, kept servers at 99.9% uptime and "
                            "helped the startup expand to three cities.",
         loot="22+", loot_label="projects live", colour=PINK),
    dict(start=date(2018, 4, 1), end=date(2019, 11, 30), company="TEZ Financial Services", role="Full stack developer",
         city="Karachi", text="Verification portal with fraud analysis, MIS reporting portals and automated "
                              "bank reconciliation. React, Node.js, PHP, Python.",
         loot="$30K", loot_label="fraud savings", colour=GOLD),
]


def wrap_px(s, max_w):
    lines, cur = [], ""
    for word in s.split():
        trial = (cur + " " + word).strip()
        if text_width(trial) <= max_w or not cur:
            cur = trial
        else:
            lines.append(cur)
            cur = word
    return lines + ([cur] if cur else [])


def build_quests(today):
    W = 880
    X_DATE, X_CO, X_TXT, X_LOOT = 24, 168, 384, 856
    TXT_W = 736 - X_TXT
    rows = []
    for q in QUESTS:
        q["lines"] = wrap_px(q["text"], TXT_W)
        q["co"] = wrap_px(q["company"], X_TXT - X_CO - 12)
        rows.append(max((2 + len(q["co"])) * 18 + 6, len(q["lines"]) * 18) + 26)
    top = 84
    H = top + sum(rows) + 96
    p = Pix()
    frame(p, 0, 0, W, H, PANEL, EDGE, step=6)
    text(p, 24, 20, "QUEST LOG", CREAM, scale=2)
    years, rem, months = career_level(today)
    right = f"{years} years {rem} months of XP"
    text(p, W - 24 - text_width(right), 28, right, MUTED)
    p.hline(16, W - 17, 66, EDGE)
    y = top
    for q, h in zip(QUESTS, rows):
        active = q["end"] is None
        tag = "ACTIVE" if active else "DONE"
        tw_ = text_width(tag) + 10
        p.rect(X_DATE, y, tw_, 18, q["colour"] if active else "#232a47")
        text(p, X_DATE + 5, y + 1, tag, BG if active else MUTED)
        end = "now" if active else q["end"].strftime("%m/%Y")
        text(p, X_DATE, y + 24, q["start"].strftime("%m/%Y"), CREAM)
        text(p, X_DATE, y + 42, f"to {end}", MUTED)
        for i, line in enumerate(q["co"]):
            text(p, X_CO, y + i * 18, line, CREAM, bold=True)
        off = (len(q["co"]) - 1) * 18
        text(p, X_CO, y + off + 19, q["role"], q["colour"])
        text(p, X_CO, y + off + 37, q["city"], MUTED)
        for i, line in enumerate(q["lines"]):
            text(p, X_TXT, y + i * 18, line, "#c9cfe2")
        lw = text_width(q["loot"], 2)
        text(p, X_LOOT - lw, y - 4, q["loot"], GOLD, scale=2)
        text(p, X_LOOT - text_width(q["loot_label"]), y + 28, q["loot_label"], MUTED)
        y += h
        p.hline(16, W - 17, y - 12, "#1f2645")
    # career timeline: one segment per quest, still growing for the active one
    span0 = date(2018, 1, 1)
    span1 = date(today.year + 1, 1, 1)
    bx0, bx1 = 24, W - 24
    by = y + 6

    def xpos(d):
        return bx0 + round((bx1 - bx0) * (d - span0).days / (span1 - span0).days)

    text(p, 24, by, "Timeline", MUTED)
    by += 22
    p.rect(bx0, by, bx1 - bx0, 14, "#0c1022")
    for q in QUESTS:
        a, b = xpos(q["start"]), xpos(q["end"] or today)
        p.rect(a + 1, by + 2, max(2, b - a - 1), 10, q["colour"])
    for yr in range(2018, today.year + 1):
        xx = xpos(date(yr, 1, 1))
        p.vline(xx, by + 14, by + 17, DIM)
        label = str(yr)
        text(p, min(xx + 3, bx1 - text_width(label)), by + 18, label, DIM)
    desc = ("Quest log of Shayan Shaikh's career: " + "; ".join(
        f"{q['role']} at {q['company']}, {q['city']}, {q['start']:%m/%Y} to "
        f"{'now' if q['end'] is None else format(q['end'], '%m/%Y')}" for q in QUESTS) + ".")
    return svg_doc(W, H, "Quest log", desc, p.paths(), pixes=(p,))


# ----------------------------------------------------------------------------- stats board
F57 = {
    "0": ["01110", "10001", "10011", "10101", "11001", "10001", "01110"],
    "1": ["00100", "01100", "00100", "00100", "00100", "00100", "01110"],
    "2": ["01110", "10001", "00001", "00010", "00100", "01000", "11111"],
    "3": ["11110", "00001", "00001", "01110", "00001", "00001", "11110"],
    "4": ["00010", "00110", "01010", "10010", "11111", "00010", "00010"],
    "5": ["11111", "10000", "11110", "00001", "00001", "10001", "01110"],
    "6": ["00110", "01000", "10000", "11110", "10001", "10001", "01110"],
    "7": ["11111", "00001", "00010", "00100", "01000", "01000", "01000"],
    "8": ["01110", "10001", "10001", "01110", "10001", "10001", "01110"],
    "9": ["01110", "10001", "10001", "01111", "00001", "00010", "01100"],
    "+": ["00000", "00100", "00100", "11111", "00100", "00100", "00000"],
    "-": ["00000", "00000", "00000", "11111", "00000", "00000", "00000"],
    ".": ["00000", "00000", "00000", "00000", "00000", "01100", "01100"],
    "%": ["11000", "11001", "00010", "00100", "01000", "10011", "00011"],
    "$": ["00100", "01111", "10100", "01110", "00101", "11110", "00100"],
    "K": ["10001", "10010", "10100", "11000", "10100", "10010", "10001"],
    "M": ["10001", "11011", "10101", "10101", "10001", "10001", "10001"],
    "S": ["01111", "10000", "10000", "01110", "00001", "00001", "11110"],
    "T": ["11111", "00100", "00100", "00100", "00100", "00100", "00100"],
    "A": ["01110", "10001", "10001", "11111", "10001", "10001", "10001"],
}
GREEN = "#6fe08a"


def big(p, x, y, s, c, scale):
    for ch in s:
        for ry, row in enumerate(F57[ch]):
            for rx, bit in enumerate(row):
                if bit == "1":
                    p.rect(x + rx * scale, y + ry * scale, scale, scale, c)
        x += 6 * scale


def build_stats(today):
    years, _, _ = career_level(today)
    cards = [
        (f"{years}+", "years of full-stack", "engineering", GOLD),
        ("2-3M", "users migrated from", "on-prem to cloud", GOLD),
        ("200+", "payment providers", "integrated", GOLD),
        ("15+", "markets covered by", "those integrations", GOLD),
        ("99.9%", "uptime on managed", "servers & VMs", GREEN),
        ("22+", "live projects shipped", "at Techify", GREEN),
        ("$30K", "saved by a fraud", "analysis portal", GREEN),
        ("16K+", "views on a software", "systems YouTube video", GREEN),
    ]
    W, cw, ch, gap = 880, 199, 112, 12
    x0, y0, rgap = 24, 70, 22
    H = y0 + 2 * ch + rgap + 30
    p, sparkles, stars = Pix(), [], Pix()
    frame(p, 0, 0, W, H, PANEL, EDGE, step=6)
    p.rect(6, 2, W - 12, 4, "#1c2340")
    big(p, 27, 25, "STATS", "#3b4a7a", 3)
    big(p, 24, 22, "STATS", CREAM, 3)
    rnd = random.Random(30)
    for _ in range(14):
        stars.rect(rnd.randrange(140, W - 30), rnd.randrange(14, 54), 4, 4, "#3a3f6e")
    for i, (num, l1, l2, c) in enumerate(cards):
        col, row = i % 4, i // 4
        x, y = x0 + col * (cw + gap), y0 + row * (ch + rgap)
        frame(p, x + 6, y + 6, cw, ch, "#07080f", "#07080f", step=4)
        frame(p, x, y, cw, ch, "#1a1c33", "#2a2e4f", step=4)
        p.rect(x + 2, y + 2, cw - 4, 4, "#23264a")
        p.rect(x + 2, y + ch - 6, cw - 4, 4, "#12142a")
        big(p, x + 14, y + 18, num, c, 4)
        text(p, x + 14, y + 58, l1, "#f3f1e7")
        text(p, x + 14, y + 76, l2, "#a3a6c8")
        sp = Pix()
        sx, sy = x + cw - 24, y + 14
        for dx, dy in [(0, -2), (0, -1), (-2, 0), (-1, 0), (1, 0), (2, 0), (0, 1), (0, 2)]:
            sp.rect(sx + dx * 3, sy + dy * 3, 3, 3, c)
        sp.rect(sx, sy, 3, 3, "#ffffff")
        sparkles.append((sp, f'class="tw" style="animation-delay:{-(i * 0.37) % 3:.2f}s"'))
    body = (p.paths() + f'<g class="tw">{stars.paths()}</g>'
            + "".join(f"<g {a}>{sp.paths()}</g>" for sp, a in sparkles))
    css = "@keyframes tw{0%,70%{opacity:1}71%,100%{opacity:.2}}.tw{animation:tw 3s steps(1) infinite}"
    desc = "Stats: " + "; ".join(f"{n} {l1} {l2}" for n, l1, l2, _ in cards) + "."
    return svg_doc(W, H, "Stats", desc, body, css, pixes=(p,))


# ----------------------------------------------------------------------------- inventory
INVENTORY = [
    ("Frontend", TEAL, ["React", "TypeScript", "Redux", "Next.js", "JavaScript", "Vue", "HTML5", "CSS3", "Sass",
                        "Ant Design", "Material UI", "Webpack", "Vite"]),
    ("Backend and APIs", BLUE, ["Node.js", "PHP", "Laravel", "CodeIgniter", "Python", "REST", "GraphQL",
                                "Socket.IO", "JWT", "OAuth", "Keycloak", "NetSuite"]),
    ("Data and streaming", PINK, ["SQL", "Redis", "Kafka", "Elasticsearch", "PostgreSQL", "MySQL", "SQL Server",
                                  "MongoDB", "SQLite", "Firebase"]),
    ("Cloud and delivery", GOLD, ["Docker", "AWS", "Kubernetes", "Jenkins", "CI/CD", "Linux", "Git", "GitHub",
                                  "Bitbucket", "Jira", "Agile", "Scrum"]),
]
DAILY = {"React", "TypeScript", "Redux", "Node.js", "SQL", "Redis", "Kafka", "Elasticsearch"}


def build_inventory():
    W = 880
    p = Pix()
    slots = []
    y = 84
    for name, colour, items in INVENTORY:
        slots.append(("label", 24, y, name, colour))
        y += 24
        x = 24
        for it in items:
            sw = text_width(it) + 20
            if x + sw > W - 24:
                x = 24
                y += 36
            slots.append(("slot", x, y, it, colour))
            x += sw + 8
        y += 36 + 18
    H = y + 6
    frame(p, 0, 0, W, H, PANEL, EDGE, step=6)
    text(p, 24, 20, "INVENTORY", CREAM, scale=2)
    legend = "Gold slots are in daily use at Coolbet"
    lx = W - 24 - text_width(legend)
    text(p, lx, 28, legend, MUTED)
    p.hline(16, W - 17, 66, EDGE)
    for kind, x, yy, s, colour in slots:
        if kind == "label":
            p.rect(x, yy + 4, 8, 8, colour)
            text(p, x + 14, yy, s, colour)
        else:
            daily = s in DAILY
            sw = text_width(s) + 20
            frame(p, x, yy, sw, 28, "#1c2340" if not daily else "#2a2a35", GOLD if daily else "#323b63", step=2)
            text(p, x + 10, yy + 6, s, CREAM if daily else "#c9cfe2")
    desc = "Inventory of tools. " + " ".join(f"{n}: {', '.join(i)}." for n, _, i in INVENTORY)
    return svg_doc(W, H, "Inventory", desc, p.paths(), pixes=(p,))


# ----------------------------------------------------------------------------- footer skyline
def build_footer():
    W, H, s = 880, 72, 4
    gw, gh = W // s, H // s
    p = Pix()
    for y in range(gh):
        c = SKY[min(len(SKY) - 1, 1 + y * (len(SKY) - 1) // gh)]
        p.hline(0, gw - 1, y, c)
    rnd = random.Random(12)
    for _ in range(26):
        p.set(rnd.randrange(gw), rnd.randrange(0, 8), "#c9d4ff")
    x = 0
    while x < gw:
        w = rnd.choice([5, 6, 7, 8])
        top = rnd.randrange(8, 12)
        p.rect(x, top, w, gh - top, CITY)
        for k in range(w // 2 + 1):
            p.hline(x + k, x + w - 1 - k, top - 1 - k, CITY)
        for _ in range(2):
            if rnd.random() < .7:
                p.set(x + rnd.randrange(1, w - 1), rnd.randrange(top + 1, gh - 2), LIT if rnd.random() < .7 else LIT2)
        x += w
    # landmark spires spaced along the strip
    for cx, top, h in [(40, 6, 5), (118, 7, 4), (190, 8, 3)]:
        p.rect(cx - 2, top, 5, gh - top, CITY)
        for k in range(h):
            p.hline(cx - max(0, 2 - k // 2), cx + max(0, 2 - k // 2), top - 1 - k, CITY)
        p.vline(cx, top - h - 3, top - h, CITY)
    p.hline(0, gw - 1, gh - 1, "#05070f")
    for k, w in enumerate((2, 1)):  # stepped corners
        for x in list(range(w)) + list(range(gw - w, gw)):
            p.set(x, k, None)
            p.set(x, gh - 1 - k, None)
    body = f'<g transform="scale({s})">{p.paths()}</g>'
    return svg_doc(W, H, "Footer", "Pixel skyline of Tallinn at night", body)


# ----------------------------------------------------------------------------- main
def main():
    now = datetime.now(TZ)
    data = None
    demo = "--demo" in sys.argv
    if demo:  # sample data for previews only, never committed
        rnd = random.Random(3)
        start = now.date() - timedelta(days=370)
        days = []
        for i in range(371):
            d = start + timedelta(days=i)
            lv = 0 if d.weekday() >= 5 and rnd.random() < .6 else rnd.choice([0, 1, 1, 2, 2, 3, 4])
            days.append((d.isoformat(), lv))
        data = {"contributions": 1234, "repos": 53, "followers": 7, "days": days}
    else:
        try:
            data = fetch_github()
        except Exception as e:  # keep the previous image rather than publishing a broken one
            print(f"GitHub API failed: {e}", file=sys.stderr)
            sys.exit(1)
    if data is None:  # offline first render: numbers from the public profile, grid fills in on the first run
        data = {"contributions": None, "repos": int(os.environ.get("REPOS", 0)),
                "followers": int(os.environ.get("FOLLOWERS", 0)), "days": []}
    save("pixel-room.svg", build_hero(now, data))
    if demo:
        return
    save("quest-log.svg", build_quests(now.date()))
    save("stats.svg", build_stats(now.date()))
    save("inventory.svg", build_inventory())
    save("footer.svg", build_footer())
    for name, label, accent in [("btn-email.svg", "Email", GOLD), ("btn-linkedin.svg", "LinkedIn", BLUE),
                                ("btn-youtube.svg", "YouTube", RED), ("btn-hackerrank.svg", "HackerRank", TEAL)]:
        save(name, build_button(label, accent))


if __name__ == "__main__":
    main()
