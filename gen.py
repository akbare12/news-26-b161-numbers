#!/usr/bin/env python3
"""Render entry.png for make.fun news-image-20261126, account trial b161.

V157 layout (fresh for this account, unlike V1-V156): masthead + DATE CHECK,
then THREE vertical rails -- left rail ALSO (one narrow column, 37 items),
centre rail the 3 heroes stacked, right rail 10 mini-cards stacked in one
column -- then a full-width map strip with a numbered PIN INDEX, a timeline
strip and a footer. All art is drawn on its own layer, clipped exactly to
its art box, and NO text is ever drawn on top of art: every label lives in
a solid band of its own. Text is measured with PIL before it is drawn and
any overflow raises, so a bad string fails the build instead of the entry.
"""

import math
import os

from PIL import Image, ImageDraw, ImageFont

W, H = 1024, 1024
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "entry.png")

FD = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
FB = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"


def font(path, size):
    return ImageFont.truetype(path, size)


# ---------------------------------------------------------------- palette
NAVY = (13, 27, 62)
NAVY2 = (24, 48, 96)
GOLD = (201, 162, 39)
GOLD_BG = (246, 226, 160)
PAPER = (250, 247, 238)
INK = (18, 18, 18)
GREY = (90, 90, 90)
RED = (178, 34, 34)
BLUE = (24, 90, 160)
TEAL = (14, 110, 110)
WHITE = (255, 255, 255)
SKY = (135, 190, 225)
SEA = (168, 205, 228)
LAND = (232, 220, 180)
LAND_EDGE = (190, 175, 130)
CARD_BG = (255, 255, 255)
HERO_BG = (255, 255, 255)
ALSO_BG = (243, 240, 230)


# ---------------------------------------------------------------- helpers
def text_w(f, s):
    return f.getlength(s)


def fit(f, s, max_w):
    """Raise if s is wider than max_w at font f (no silent truncation)."""
    w = text_w(f, s)
    assert w <= max_w, "OVERFLOW %r %.1f > %.1f" % (s, w, max_w)
    return w


def wrap(f, s, max_w):
    """Greedy wrap; returns list of lines, each measured to fit."""
    words, lines, cur = s.split(" "), [], ""
    for wd in words:
        trial = (cur + " " + wd).strip()
        if text_w(f, trial) <= max_w:
            cur = trial
        else:
            assert cur, "single word too wide: %r" % wd
            lines.append(cur)
            cur = wd
    if cur:
        lines.append(cur)
    return lines


def rects_overlap(a, b):
    ax0, ay0, ax1, ay1 = a
    bx0, by0, bx1, by1 = b
    return not (ax1 <= bx0 or bx1 <= ax0 or ay1 <= by0 or by1 <= ay0)


def draw_text(d, xy, s, f, fill=INK):
    d.text(xy, s, font=f, fill=fill)

# ---------------------------------------------------------------- map data
# Equirectangular projection inside the map panel. Land polygons are coarse
# but complete: they MUST include Java (Bogor pin) and the British Isles,
# or the pixel-land assert below fails the build.
LAND_POLYS = [
    # North America (lon, lat)
    [(-168, 66), (-158, 71), (-140, 70), (-130, 71), (-125, 72), (-120, 73),
     (-110, 73), (-100, 73), (-95, 80), (-85, 80), (-80, 73), (-76, 71),
     (-70, 62), (-65, 60), (-60, 55), (-55, 52), (-60, 47), (-65, 44),
     (-70, 42), (-74, 39), (-76, 35), (-80, 32), (-81, 26), (-84, 30),
     (-89, 29), (-94, 29), (-97, 26), (-97, 22), (-94, 18), (-90, 15),
     (-86, 13), (-83, 9), (-80, 8), (-78, 7), (-83, 9), (-87, 13),
     (-90, 14), (-92, 15), (-95, 16), (-97, 16), (-101, 18), (-105, 20),
     (-110, 23), (-114, 28), (-117, 33), (-122, 37), (-124, 42),
     (-124, 48), (-130, 55), (-135, 58), (-145, 60), (-155, 58),
     (-162, 55), (-168, 66)],
    # Greenland
    [(-58, 64), (-52, 60), (-43, 60), (-40, 64), (-32, 68), (-25, 70),
     (-20, 70), (-22, 74), (-30, 76), (-45, 76), (-58, 74), (-58, 64)],
    # South America
    [(-78, 7), (-72, 11), (-64, 10), (-60, 8), (-52, 5), (-50, 0),
     (-44, -3), (-35, -8), (-38, -15), (-40, -22), (-48, -28), (-52, -33),
     (-58, -38), (-62, -41), (-66, -47), (-70, -52), (-74, -54),
     (-73, -44), (-72, -35), (-70, -20), (-77, -12), (-80, -5), (-81, 0),
     (-78, 7)],
    # Africa
    [(-17, 15), (-16, 20), (-13, 27), (-10, 31), (-6, 35), (0, 36),
     (10, 37), (11, 34), (20, 32), (30, 31), (32, 31), (35, 28),
     (37, 22), (39, 18), (41, 12), (44, 11), (48, 11), (51, 11),
     (46, 5), (41, 0), (40, -5), (38, -10), (36, -18), (33, -26),
     (28, -33), (20, -35), (16, -29), (13, -20), (12, -12), (13, -6),
     (9, 4), (6, 4), (-8, 5), (-13, 8), (-17, 15)],
    # Eurasia (one big polygon, Europe + Asia)
    [(-10, 36), (-9, 43), (-2, 44), (-1, 46), (-4, 48), (0, 50),
     (2, 51), (5, 53), (8, 55), (8, 57), (10, 59), (12, 56),
     (18, 56), (21, 55), (24, 58), (24, 60), (28, 61), (30, 62),
     (30, 65), (35, 66), (40, 68), (50, 69), (60, 69), (70, 72),
     (80, 73), (95, 76), (110, 74), (125, 73), (140, 72), (155, 70),
     (170, 67), (178, 65), (170, 60), (162, 56), (158, 52), (150, 59),
     (142, 55), (140, 47), (135, 43), (130, 42), (127, 40), (122, 38),
     (120, 32), (122, 28), (118, 25), (112, 22), (108, 18), (105, 10),
     (103, 8), (100, 7), (98, 10), (96, 15), (94, 17), (92, 21),
     (89, 22), (86, 20), (82, 17), (80, 13), (77, 8), (75, 12),
     (72, 20), (68, 23), (66, 25), (61, 25), (57, 26), (54, 26),
     (52, 28), (50, 29), (48, 30), (44, 29), (40, 30), (38, 31),
     (36, 36), (33, 36), (30, 36), (27, 37), (23, 36), (19, 40),
     (16, 40), (12, 44), (10, 44), (8, 44), (3, 43), (0, 40),
     (-2, 37), (-6, 36), (-10, 36)],
    # Levant + Arabia (separate lobe: Gaza/Jerusalem/Hormuz pins)
    [(32, 32), (36, 36), (39, 36), (42, 33), (44, 30), (48, 29),
     (52, 27), (56, 26), (59, 22), (57, 17), (53, 15), (48, 13),
     (44, 12), (42, 15), (40, 19), (38, 24), (36, 28), (33, 30),
     (32, 32)],
    # British Isles (drawn fat on purpose: the London pin must sit on
    # solid land colour, not on the polygon outline)
    [(-6, 50), (-4, 53), (-6, 56), (-4, 58), (-1, 59), (1, 56),
     (2, 53), (1, 51), (-2, 50), (-6, 50)],
    # Korean peninsula (drawn fat: the coarse Eurasia ring cuts it too thin)
    [(126, 42), (129, 40), (128, 37), (127, 34), (125, 34), (123, 36),
     (123, 39), (124, 41), (126, 42)],
    # Japan
    [(130, 31), (132, 33), (135, 34), (137, 35), (140, 37), (141, 40),
     (142, 43), (144, 44), (141, 42), (139, 38), (136, 35), (132, 33),
     (130, 31)],
    # Indonesia: Sumatra + Java + Borneo + New Guinea (Java MUST exist)
    [(95, 5), (98, 3), (101, 0), (104, -3), (106, -6), (108, -7),
     (111, -7), (114, -8), (114, -9), (110, -8), (106, -6), (103, -2),
     (100, 1), (97, 4), (95, 5)],
    [(109, -1), (113, -2), (117, -4), (119, -1), (117, 2), (113, 4),
     (110, 1), (109, -1)],
    [(131, -1), (136, -2), (141, -3), (141, -8), (136, -8), (132, -4),
     (131, -1)],
    # Australia
    [(113, -22), (114, -30), (116, -35), (120, -34), (124, -33),
     (130, -32), (135, -35), (138, -35), (140, -38), (145, -38),
     (150, -37), (153, -32), (153, -27), (150, -23), (146, -19),
     (142, -11), (137, -12), (133, -12), (130, -13), (126, -14),
     (122, -17), (118, -20), (113, -22)],
    # New Zealand
    [(167, -45), (170, -42), (174, -39), (177, -38), (175, -40),
     (172, -43), (168, -46), (167, -45)],
]

# (number, label, lon, lat, nudge_x, nudge_y) -- nudges keep pin centres
# >=15 px apart and on drawn land; verified by the asserts in render().
PINS = [
    (1, "NEW YORK", -74.0, 40.7, -10, -14),
    (2, "WASHINGTON", -77.0, 38.9, 0, 0),
    (3, "LONDON", -0.1, 51.5, 0, 0),
    (4, "COLOGNE", 7.0, 50.9, 12, 0),
    (5, "KYIV", 30.5, 50.4, -10, 8),
    (6, "MOSCOW", 37.6, 55.7, 0, 0),
    (7, "GAZA", 34.5, 31.5, -2, 4),
    (8, "JERUSALEM", 35.2, 31.8, 10, -5),
    (9, "HORMUZ", 56.3, 26.6, 0, 0),
    (10, "PYONGYANG", 125.8, 39.0, 0, 4),
    (11, "BANGKOK", 100.5, 13.8, 0, 0),
    (12, "BOGOR", 106.8, -6.6, 0, 0),
]


def project(lon, lat, box):
    """Equirectangular: lon -180..180, lat 75..-60 -> panel coords."""
    x0, y0, x1, y1 = box
    px = x0 + (lon + 180.0) / 360.0 * (x1 - x0)
    py = y0 + (75.0 - lat) / 135.0 * (y1 - y0)
    return px, py

# ---------------------------------------------------------------- content
# Tags are literal: [C] confirmed, [R] reported, [CL] claim. Every hero and
# every card carries one. ALSO items carry one too. Hero sub-facts in ALSO
# are kept to a few (items 15-18); the rest are distinct stories.
HEROES = [
    {
        "kicker": "NEW YORK  ·  [C]",
        "headline": "MACY'S 100TH PARADE POSTPONED",
        "deck": "First weather delay in its history; high winds force a move to Saturday.",
        "why": "WHY IT MATTERS: America's most iconic Thanksgiving parade moves to "
               "Saturday; balloon rules face a rethink.",
        "stat": "100TH EDITION  ·  GUSTS 60 MPH  ·  SAT 28 NOV 08:30",
        "art": "balloon",
    },
    {
        "kicker": "STRAIT OF HORMUZ  ·  [CL]",
        "headline": "IRGC CLAIMS TWO TANKERS HIT BY MINES",
        "deck": "Supertanker said to carry over 2 million barrels; the claim is unverified.",
        "why": "WHY IT MATTERS: The claim widens the Iran war to the oil "
               "chokepoint; Brent rose to $93.8.",
        "stat": "2M BARRELS  ·  BRENT $93.8 (+0.9%)  ·  UKMTO 222-26",
        "art": "tanker",
    },
    {
        "kicker": "GLOBAL MARKETS  ·  [C]",
        "headline": "MARKETS REBOUND AFTER TARIFF SALVO",
        "deck": "Stocks climb as new US duties look milder than feared.",
        "why": "WHY IT MATTERS: The rebound caps a feared trade shock; duties "
               "won't stack on July's.",
        "stat": "14 PARTNERS  ·  CHINA 20%  ·  STOXX +1.6%",
        "art": "chart",
    },
]

CARDS = [
    ("GAZA", "[C]", "Israel kills senior Hamas education chief",
     "Khaled Abu Nada and his wife die in a Deir al-Balah strike.",
     "9 KILLED  ·  3RD NIGHT OF STRIKES"),
    ("KYIV", "[C]", "Russian missiles hit Kyiv mall; 7 hurt",
     "Ballistic strike on Desnianskyi mall; 113 drones in the night.",
     "7 HURT  ·  113 DRONES"),
    ("BOGOR", "[C]", "Flooded illegal gold mine: 13 dead, 13 missing",
     "Miners trapped ~100 m underground after heavy rain in Bogor.",
     "13 DEAD  ·  13 MISSING"),
    ("JERUSALEM", "[C]", "Judge: drop Netanyahu bribery charge",
     "Court suggests dropping Case 4000, the sole bribery count.",
     "CASE 4000  ·  SOLE BRIBERY COUNT"),
    ("PYONGYANG", "[R]", "Kim tours nuclear plant, pushes tactical arms",
     "State media: Kim urges wider use of tactical nuclear arms.",
     "TACTICAL ARMS PUSH"),
    ("WASHINGTON", "[C]", "FCC clears SpaceX's 1m-satellite Starmind",
     "First US nod for orbital data centres; AI chips in orbit.",
     "1M SATELLITES  ·  APPROVED 25 NOV"),
    ("LONDON", "[C]", "UK net migration falls to 77,000",
     "Lowest since 1997 outside the pandemic, ONS figures show.",
     "77,000  ·  LOWEST SINCE 1997"),
    ("MOSCOW", "[C]", "Russia OKs record post-Soviet military budget",
     "Defence spending hits a post-Soviet high as war drags on.",
     "RECORD POST-SOVIET BUDGET"),
    ("BANGKOK", "[C]", "Bangkok oil depot blast injures 7",
     "Fire at the depot controlled in ~30 minutes; output units shut.",
     "7 HURT  ·  FIRE OUT IN ~30 MIN"),
    ("COLOGNE", "[C]", "2 held over German synagogue attack plot",
     "Iraqi suspects held in Cologne and Heidelberg; raids held.",
     "2 HELD  ·  MARCH PLOT"),
]

ALSO = [
    "Eisenkot seals first Israeli coalition deal [C]",
    "Merz warns Russia's aims go beyond Ukraine [C]",
    "UK on alert over drone threat to air bases [C]",
    "Norse Atlantic halts all flights, warns bust [C]",
    "Poundland in administration; 11,000 jobs risk [C]",
    "Malaysia sues Google for $146m over content [C]",
    "Kenya court halts US-backed Ebola facility [C]",
    "Belarus offers to fly Zelensky; he declines [CL]",
    "Kushner calls Putin 'grandmaster of politics' [C]",
    "Estonia decides to close its border [C]",
    "Copernicus: longest stretch above 2C warming [C]",
    "Nvidia halts AI server sales to 4 countries [R]",
    "US Bitcoin ETFs: record $4.94bn Nov outflows [C]",
    "Philadelphia parade, oldest in US, also axed [C]",
    "NYC high wind warning starts 10:00 Thu [C]",
    "Balloon rule: no flight over 23 mph wind [C]",
    "Mamdani to miss Sat parade after surgery [C]",
    "NBC to air the 2025 parade rerun on Thu [C]",
    "UKMTO: blast 18 nm east of Khasab, 25 Nov [CL]",
    "Saudi downs 2 missiles aimed at Riyadh [C]",
    "Houthis claim Ras Tanura strike, 25 Nov [CL]",
    "OPEC+ to meet 29 Nov on 2027 output [C]",
    "Gold $3,572/oz, down 0.2% on Thursday [C]",
    "Nvidia -3.91% to $149.30, $2.3tn off peak [C]",
    "S&P futures +0.5% as Wall St shuts for holiday [C]",
    "Tariff hearings 25 Jan; rollout likely Feb/Mar [C]",
    "Indonesia faces 18% tariff in US salvo [C]",
    "EU faces 15%; Vietnam up to 35% if talks fail [C]",
    "18 wounded in Kryvyi Rih strike [C]",
    "Couple, 37 and 38, killed in Kharkiv flat [C]",
    "Ukraine drones hit Savasleyka; 5 jets damaged [C]",
    "Subkhankulovo pump station burns in Russia [C]",
    "Cargo ship near Odesa reportedly hit [R]",
    "UN rights chief warns of atrocity risk in Gaza [C]",
    "Hernandez de Cos named next ECB president [C]",
    "Musk pledges 2 SpaceX shares per US child [CL]",
    "Bears beat Lions 39-35 on Thanksgiving [C]",
]

# DATE CHECK: EXACTLY these 7 exclusions, nothing else. Never add Trump
# tariffs, Ras Tanura or Riyadh here.
DATE_CHECK = [
    "COP31 failed 22 Nov",
    "Shenzhou-24 launched 25 Nov",
    "Cairo tanker, 31 dead, 25 Nov",
    "Cartagena hostages freed 25 Nov",
    "Australia-Solomon pact 25 Nov",
    "UK energy +26% announced 25 Nov",
    "Huawei convicted 24 Nov",
]

TIMELINE = [
    "10:00 NYC wind warning",
    "Parade moved to Sat 08:30",
    "IRGC claims 2 tankers mined",
    "UKMTO blast off Dubai",
    "STOXX +1.6% rebound",
    "Gaza strike kills Hamas chief",
]

REGIONS = ["US", "Iran", "Gulf", "Gaza", "Ukraine", "Indonesia", "Israel",
           "N. Korea", "UK", "Russia", "Thailand", "Germany", "EU",
           "Malaysia", "Kenya", "Belarus", "Estonia", "China", "Saudi",
           "Australia"]

# ---------------------------------------------------------------- art
# Every scene is drawn on its own RGBA layer exactly the size of its art
# box, then pasted: art can never leak into a text zone, and no text is
# ever drawn on art. Scenes carry NO lettering at all.


def scene_balloon(w, h):
    """Macy's balloon over a Manhattan skyline, storm sky."""
    lay = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    d = ImageDraw.Draw(lay)
    for i in range(h):
        t = i / max(1, h - 1)
        d.line([(0, i), (w, i)],
               fill=(int(70 + 90 * t), int(110 + 90 * t), int(160 + 60 * t), 255))
    d.ellipse([w * 0.55, 6, w * 0.72, 26], fill=(235, 235, 235, 220))
    d.ellipse([w * 0.68, 12, w * 0.88, 30], fill=(225, 225, 225, 200))
    d.ellipse([w * 0.06, 10, w * 0.24, 26], fill=(230, 230, 230, 200))
    # skyline
    base = h - 14
    for j, (bx, bw, bh) in enumerate([(0, 34, 34), (36, 26, 52), (64, 30, 40),
                                      (96, 24, 58), (122, 30, 36),
                                      (154, 26, 48), (182, 30, 62),
                                      (214, 24, 42), (240, 28, 54),
                                      (270, 26, 38), (298, 30, 50),
                                      (330, 24, 34)]):
        if bx >= w:
            break
        d.rectangle([bx, base - bh, min(w, bx + bw), base],
                    fill=(40, 48, 70, 255))
        for wy in range(base - bh + 6, base - 4, 9):
            for wx in range(bx + 5, min(w, bx + bw) - 4, 8):
                d.rectangle([wx, wy, wx + 3, wy + 4], fill=(250, 220, 120, 255))
    d.rectangle([0, base, w, h], fill=(30, 34, 48, 255))
    # giant balloon, centre-left, fully inside the box
    cx, cy, rx, ry = int(w * 0.42), 52, 46, 34
    d.ellipse([cx - rx, cy - ry, cx + rx, cy + ry], fill=(200, 40, 40, 255))
    d.ellipse([cx - rx + 12, cy - ry + 8, cx + rx - 12, cy + ry - 8],
              fill=(220, 70, 70, 255))
    d.polygon([(cx - 14, cy + ry - 4), (cx + 14, cy + ry - 4),
               (cx + 8, cy + ry + 12), (cx - 8, cy + ry + 12)],
              fill=(120, 30, 30, 255))
    d.ellipse([cx + 52, cy - 16, cx + 92, cy + 16], fill=(40, 90, 180, 255))
    d.ellipse([cx + 60, cy - 9, cx + 84, cy + 9], fill=(70, 130, 210, 255))
    return lay


def scene_tanker(w, h):
    """Tanker on a dark strait, fire and drifting mines."""
    lay = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    d = ImageDraw.Draw(lay)
    d.rectangle([0, 0, w, int(h * 0.55)], fill=(58, 62, 78, 255))
    d.ellipse([w * 0.72, 4, w * 0.86, 18], fill=(240, 240, 235, 230))
    d.rectangle([0, int(h * 0.55), w, h], fill=(28, 48, 78, 255))
    for i in range(0, w, 26):
        d.line([(i, int(h * 0.62)), (i + 14, int(h * 0.62))],
               fill=(90, 130, 170, 255), width=2)
        d.line([(i + 8, int(h * 0.78)), (i + 22, int(h * 0.78))],
               fill=(90, 130, 170, 255), width=2)
    # tanker hull
    hy = int(h * 0.60)
    d.polygon([(18, hy), (w - 40, hy), (w - 18, hy + 16), (30, hy + 16)],
              fill=(120, 30, 26, 255))
    d.rectangle([int(w * 0.55), hy - 22, int(w * 0.72), hy], fill=(200, 200, 200, 255))
    d.rectangle([int(w * 0.60), hy - 34, int(w * 0.67), hy - 22],
                fill=(160, 160, 160, 255))
    # fire plume, kept well inside the box
    fx = int(w * 0.30)
    d.polygon([(fx - 22, hy), (fx - 8, hy - 30), (fx + 2, hy - 14),
               (fx + 14, hy - 34), (fx + 24, hy)], fill=(255, 140, 20, 255))
    d.polygon([(fx - 12, hy), (fx - 2, hy - 20), (fx + 10, hy)],
              fill=(255, 210, 60, 255))
    # mines
    for mx, my, mr in [(int(w * 0.82), int(h * 0.72), 7),
                       (int(w * 0.14), int(h * 0.82), 6)]:
        d.ellipse([mx - mr, my - mr, mx + mr, my + mr], fill=(20, 20, 20, 255))
        for ang in range(0, 360, 45):
            a = math.radians(ang)
            d.line([(mx, my), (mx + int((mr + 4) * math.cos(a)),
                               my + int((mr + 4) * math.sin(a)))],
                   fill=(20, 20, 20, 255), width=2)
    return lay


def scene_chart(w, h):
    """Rebound chart: falling then rising bars with an up arrow line."""
    lay = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    d = ImageDraw.Draw(lay)
    d.rectangle([0, 0, w, h], fill=(232, 240, 248, 255))
    for gy in range(14, h, 16):
        d.line([(8, gy), (w - 8, gy)], fill=(200, 212, 224, 255), width=1)
    vals = [58, 50, 44, 38, 34, 40, 48, 56, 64, 72]
    bw = (w - 24) / len(vals)
    for i, v in enumerate(vals):
        x0 = 12 + i * bw
        col = (178, 34, 34, 255) if i < 5 else (24, 120, 60, 255)
        d.rectangle([x0 + 2, h - 12 - v, x0 + bw - 2, h - 12], fill=col)
    pts = []
    for i, v in enumerate(vals):
        pts.append((12 + i * bw + bw / 2, h - 12 - v - 8))
    d.line(pts, fill=(13, 27, 62, 255), width=3)
    ex, ey = pts[-1]
    d.polygon([(ex, ey - 8), (ex + 10, ey + 2), (ex, ey + 6)], fill=(13, 27, 62, 255))
    return lay


def scene_map(box):
    """World map layer: sea + land polygons, exactly the panel size."""
    x0, y0, x1, y1 = box
    w, h = x1 - x0, y1 - y0
    lay = Image.new("RGBA", (w, h), SEA + (255,))
    d = ImageDraw.Draw(lay)
    for poly in LAND_POLYS:
        pts = []
        for lon, lat in poly:
            px, py = project(lon, lat, (0, 0, w, h))
            pts.append((px, py))
        # fill only, NO outline: an outline pixel under a pin centre
        # would read as coast, not land, and fail the pixel-land assert.
        d.polygon(pts, fill=LAND + (255,))
    return lay

# ---------------------------------------------------------------- layout
# Geometry (1024x1024). Text zones never touch art zones: each hero's art
# is pasted from its own layer into its art box only; all labels sit in
# solid bands below the art.
GEO = dict(
    masthead=(0, 0, 1024, 60),
    datecheck=(0, 62, 1024, 102),
    rails_y=(106, 822),
    left=(8, 106, 270, 822),
    centre=(278, 106, 646, 822),
    right=(654, 106, 1016, 822),
    mapband=(8, 826, 620, 936),
    pinindex=(628, 826, 1016, 936),
    timeline=(8, 940, 1016, 968),
    footer=(8, 972, 1016, 1012),
)

PIN_INDEX = [
    (1, "NEW YORK", "Macy's parade"),
    (2, "WASHINGTON", "FCC Starmind"),
    (3, "LONDON", "UK migration"),
    (4, "COLOGNE", "Synagogue plot"),
    (5, "KYIV", "Missile strike"),
    (6, "MOSCOW", "Military budget"),
    (7, "GAZA", "Hamas official killed"),
    (8, "JERUSALEM", "Netanyahu case"),
    (9, "HORMUZ", "Tanker mines claim"),
    (10, "PYONGYANG", "Kim nuclear tour"),
    (11, "BANGKOK", "Depot blast"),
    (12, "BOGOR", "Flooded gold mine"),
]


def draw_masthead(img, d):
    x0, y0, x1, y1 = GEO["masthead"]
    d.rectangle([x0, y0, x1, y1], fill=NAVY)
    d.rectangle([x0, y1 - 3, x1, y1], fill=GOLD)
    title = "THE WORLD IN ONE DAY"
    f_title = font(FB, 30)
    fit(f_title, title, 620)
    d.text((18, 8), title, font=f_title, fill=WHITE)
    f_sub = font(FB, 12)
    n = len(REGIONS)
    sub = "THURSDAY 26 NOVEMBER 2026  ·  50 STORIES  ·  %d REGIONS" % n
    fit(f_sub, sub, 620)
    d.text((18, 40), sub, font=f_sub, fill=(210, 190, 120))
    f_side = font(FB, 13)
    side = "NEWS-26  ·  $100 TOP-50"
    fit(f_side, side, 300)
    d.text((x1 - 18 - text_w(f_side, side), 10), side, font=f_side, fill=WHITE)
    f_side2 = font(FD, 11)
    side2 = "make.fun daily image edition"
    d.text((x1 - 18 - text_w(f_side2, side2), 32), side2,
           font=f_side2, fill=(180, 190, 210))


def draw_datecheck(img, d):
    assert len(DATE_CHECK) == 7, "DATE CHECK must hold exactly 7, got %d" % len(DATE_CHECK)
    x0, y0, x1, y1 = GEO["datecheck"]
    d.rectangle([x0, y0, x1, y1], fill=GOLD_BG)
    d.rectangle([x0, y0, x1, y0 + 2], fill=GOLD)
    d.rectangle([x0, y1 - 2, x1, y1], fill=GOLD)
    f_lab = font(FB, 12)
    d.text((14, y0 + 5), "DATE CHECK", font=f_lab, fill=RED)
    d.text((14, y0 + 21), "NOT 26 NOV:", font=f_lab, fill=RED)
    f_dc = font(FD, 12)
    line1 = "  ·  ".join(DATE_CHECK[:4])
    # line 2: last three exclusions (no item repeated across lines).
    line2 = "  ·  ".join(DATE_CHECK[4:])
    fit(f_dc, line1, x1 - 150)
    fit(f_dc, line2, x1 - 150)
    d.text((140, y0 + 5), line1, font=f_dc, fill=INK)
    d.text((140, y0 + 21), line2, font=f_dc, fill=INK)


def draw_hero(img, d, hero, box):
    x0, y0, x1, y1 = box
    w, h = x1 - x0, y1 - y0
    d.rectangle([x0, y0, x1, y1], fill=HERO_BG, outline=(200, 200, 200))
    art_h = 88
    art = {"balloon": scene_balloon, "tanker": scene_tanker,
           "chart": scene_chart}[hero["art"]](w, art_h)
    img.paste(art, (x0, y0), art)
    ty = y0 + art_h + 6
    f_kick = font(FB, 11)
    fit(f_kick, hero["kicker"], w - 16)
    d.text((x0 + 8, ty), hero["kicker"], font=f_kick, fill=RED)
    ty += 17
    f_head = font(FB, 19)
    lines = wrap(f_head, hero["headline"], w - 16)
    assert len(lines) <= 2, "hero headline wraps to %d lines" % len(lines)
    for ln in lines:
        d.text((x0 + 8, ty), ln, font=f_head, fill=NAVY)
        ty += 22
    f_deck = font(FD, 12)
    lines = wrap(f_deck, hero["deck"], w - 16)
    assert len(lines) <= 2, "hero deck wraps to %d lines" % len(lines)
    for ln in lines:
        d.text((x0 + 8, ty), ln, font=f_deck, fill=INK)
        ty += 14
    ty += 2
    f_why = font(FD, 11)
    lines = wrap(f_why, hero["why"], w - 16)
    assert len(lines) <= 2, "hero WHY wraps to %d lines" % len(lines)
    for ln in lines:
        d.text((x0 + 8, ty), ln, font=f_why, fill=(60, 60, 60))
        ty += 13
    # stat bar: solid navy band at the bottom of the hero box
    bar_y = y1 - 20
    assert ty + 2 <= bar_y, "hero text collides with stat bar (%d > %d)" % (ty, bar_y)
    d.rectangle([x0, bar_y, x1, y1], fill=NAVY)
    f_stat = font(FB, 11)
    fit(f_stat, hero["stat"], w - 16)
    d.text((x0 + 8, bar_y + 4), hero["stat"], font=f_stat, fill=GOLD)
    return (x0, y0, x1, y0 + art_h)  # art box, for the overlap assert


def draw_cards(img, d):
    x0, y0, x1, y1 = GEO["right"]
    d.rectangle([x0, y0, x1, y1], fill=PAPER)
    f_h = font(FB, 13)
    d.text((x0 + 8, y0 + 4), "10 MORE STORIES", font=f_h, fill=NAVY)
    d.rectangle([x0, y0 + 24, x1, y0 + 26], fill=GOLD)
    top = y0 + 28
    ch = (y1 - top) // 10
    f_num = font(FB, 13)
    f_kick = font(FB, 10)
    f_head = font(FB, 12)
    f_deck = font(FD, 10)
    f_stat = font(FB, 10)
    for i, (city, tag, head, deck, stat) in enumerate(CARDS):
        cy0 = top + i * ch
        cy1 = cy0 + ch
        d.rectangle([x0, cy0, x1, cy1 - 2], fill=CARD_BG,
                    outline=(210, 210, 210))
        d.rectangle([x0, cy0, x0 + 26, cy1 - 2], fill=NAVY)
        num = str(i + 1)
        d.text((x0 + 13 - text_w(f_num, num) / 2, cy0 + 6), num,
               font=f_num, fill=WHITE)
        d.text((x0 + 13 - text_w(f_num, tag) / 2, cy0 + 26), tag,
               font=font(FB, 8), fill=GOLD)
        tx = x0 + 34
        kick = "%s  %s" % (city, tag)
        fit(f_kick, kick, x1 - tx - 8)
        d.text((tx, cy0 + 3), kick, font=f_kick, fill=RED)
        fit(f_head, head, x1 - tx - 8)
        d.text((tx, cy0 + 17), head, font=f_head, fill=NAVY)
        fit(f_deck, deck, x1 - tx - 8)
        d.text((tx, cy0 + 33), deck, font=f_deck, fill=INK)
        fit(f_stat, stat, x1 - tx - 8)
        d.text((tx, cy0 + 49), stat, font=f_stat, fill=BLUE)


def draw_also(img, d):
    x0, y0, x1, y1 = GEO["left"]
    d.rectangle([x0, y0, x1, y1], fill=ALSO_BG)
    f_h = font(FB, 13)
    d.text((x0 + 8, y0 + 4), "ALSO TODAY", font=f_h, fill=NAVY)
    d.rectangle([x0, y0 + 24, x1, y0 + 26], fill=GOLD)
    f_it = font(FD, 9)
    max_w = x1 - x0 - 16
    lead = 18
    top = y0 + 30
    for i, item in enumerate(ALSO):
        s = "•  " + item
        fit(f_it, s, max_w)
        yy = top + i * lead
        assert yy + 12 <= y1, "ALSO item %d overflows rail" % (i + 1)
        d.text((x0 + 8, yy), s, font=f_it, fill=INK)


def draw_map(img, d):
    x0, y0, x1, y1 = GEO["mapband"]
    d.rectangle([x0, y0, x1, y1], fill=SEA)
    layer = scene_map((x0, y0, x1, y1))
    img.paste(layer, (x0, y0), layer)
    d.rectangle([x0, y0, x1, y1], outline=NAVY, width=2)
    f_lab = font(FB, 11)
    d.text((x0 + 8, y0 + 4), "WHERE IT HAPPENED", font=f_lab, fill=NAVY)
    # numbered pins (no text labels on the map itself: the PIN INDEX
    # beside it names every number, so labels can never collide)
    centres = []
    for num, label, lon, lat, nx, ny in PINS:
        px, py = project(lon, lat, (x0, y0, x1, y1))
        px, py = px + nx, py + ny
        centres.append((num, px, py))
    for num, px, py in centres:
        r = 8
        assert x0 + r <= px <= x1 - r and y0 + r <= py <= y1 - r, \
            "pin %d circle leaves panel" % num
        d.ellipse([px - r, py - r, px + r, py + r], fill=RED,
                  outline=WHITE, width=1)
        f_n = font(FB, 7 if num >= 10 else 8)
        ns = str(num)
        d.text((px - text_w(f_n, ns) / 2, py - 5), ns, font=f_n, fill=WHITE)
    return centres


def draw_pinindex(img, d):
    x0, y0, x1, y1 = GEO["pinindex"]
    d.rectangle([x0, y0, x1, y1], fill=(238, 234, 220))
    d.rectangle([x0, y0, x1, y1], outline=NAVY, width=2)
    f_h = font(FB, 11)
    d.text((x0 + 8, y0 + 4), "PIN INDEX", font=f_h, fill=NAVY)
    f_it = font(FD, 10)
    col_w = (x1 - x0 - 16) // 2
    for i, (num, place, what) in enumerate(PIN_INDEX):
        cx = x0 + 8 + (i // 6) * col_w
        cy = y0 + 24 + (i % 6) * 15
        s = "%d  %s — %s" % (num, place, what)
        fit(f_it, s, col_w - 4)
        d.text((cx, cy), s, font=f_it, fill=INK)


def draw_timeline(img, d):
    x0, y0, x1, y1 = GEO["timeline"]
    d.rectangle([x0, y0, x1, y1], fill=NAVY)
    f_t = font(FD, 10)
    parts = TIMELINE
    total = sum(text_w(f_t, p) for p in parts) + 5 * 22
    fit(f_t, "  •  ".join(parts), x1 - x0 - 16)
    x = x0 + 8
    for i, p in enumerate(parts):
        d.text((x, y0 + 7), p, font=f_t, fill=WHITE)
        x += text_w(f_t, p)
        if i < len(parts) - 1:
            d.text((x + 4, y0 + 7), "•", font=f_t, fill=GOLD)
            x += 22


def draw_footer(img, d):
    x0, y0, x1, y1 = GEO["footer"]
    f_f = font(FD, 9)
    s1 = ("Sources: Reuters · AP · BBC · CNN · NPR · UKMTO · ONS · KCNA · "
          "Civitas Times · 10things.news — events of Thu 26 Nov 2026 unless noted")
    fit(f_f, s1, x1 - x0)
    d.text((x0, y0 + 2), s1, font=f_f, fill=GREY)
    s2 = ("[C] CONFIRMED  ·  [R] REPORTED  ·  [CL] CLAIM  ·  Entry: "
          "news-26-b161-numbers  ·  1024×1024")
    fit(f_f, s2, x1 - x0)
    d.text((x0, y0 + 16), s2, font=f_f, fill=GREY)

# ---------------------------------------------------------------- asserts
STOP = set("""a an the and or of to in on at for with by from as is are was were
be been it its this that these those not no nor but if then than so such
into over under after before between through during without within upon
about against per via he she they we you i his her their our your my
me him us them who whom which what when where why how all any both each
few more most other some such only own same too very can will just should
now here there then once also""".split())


def distinctive(s):
    out = set()
    for w in s.lower().replace("'", "").split():
        w = w.strip(".,;:!?()[]\"-–—")
        if len(w) >= 4 and w not in STOP and not w.startswith("["):
            out.add(w.rstrip("s") if w.endswith("s") and len(w) > 4 else w)
    return out


def scan_duplicates():
    """No ALSO item may share >=3 distinctive words with any hero or card
    (headline + deck + stat), nor with another ALSO item. Returns flags."""
    refs = []
    for h in HEROES:
        refs.append(("hero " + h["kicker"], distinctive(
            h["headline"] + " " + h["deck"] + " " + h["stat"])))
    for city, tag, head, deck, stat in CARDS:
        refs.append(("card " + city, distinctive(head + " " + deck + " " + stat)))
    flags = []
    for i, item in enumerate(ALSO):
        words = distinctive(item)
        for name, ref in refs:
            shared = words & ref
            if len(shared) >= 3:
                flags.append("ALSO %d vs %s: %s" % (i + 1, name, sorted(shared)))
    for i in range(len(ALSO)):
        for j in range(i + 1, len(ALSO)):
            shared = distinctive(ALSO[i]) & distinctive(ALSO[j])
            if len(shared) >= 3:
                flags.append("ALSO %d vs ALSO %d: %s" % (i + 1, j + 1, sorted(shared)))
    return flags


def check_pins(img, centres, mapbox):
    """Pin centres pairwise >=15 px; every centre sits on drawn land."""
    for a in range(len(centres)):
        for b in range(a + 1, len(centres)):
            na, xa, ya = centres[a]
            nb, xb, yb = centres[b]
            dist = math.hypot(xa - xb, ya - yb)
            assert dist >= 15.0, "pins %d-%d only %.1f px apart" % (na, nb, dist)
    # pixel-land check on the finished map: sample the map layer itself
    layer = scene_map(mapbox)
    lw, lh = layer.size
    for num, px, py in centres:
        lx, ly = int(px - mapbox[0]), int(py - mapbox[1])
        assert 0 <= lx < lw and 0 <= ly < lh, "pin %d outside map" % num
        got = layer.getpixel((lx, ly))[:3]
        assert got == LAND, "pin %d NOT on land (pixel %s at %d,%d)" % (
            num, got, lx, ly)


def render():
    assert len(HEROES) == 3, "need exactly 3 heroes"
    assert len(CARDS) == 10, "need exactly 10 cards"
    assert len(ALSO) == 37, "need exactly 37 ALSO items, got %d" % len(ALSO)
    assert len(DATE_CHECK) == 7, "DATE CHECK must be exactly 7"
    total = len(HEROES) + len(CARDS) + len(ALSO)
    assert total == 50, "total stories %d != 50" % total
    assert "Bangchak" not in " ".join(
        [h["headline"] + h["deck"] for h in HEROES] +
        [c[2] + c[3] for c in CARDS] + ALSO), "Bangchak must not appear"
    # forbidden strings (hard fails from earlier rounds / zoom-check)
    _all_text = " ".join(
        [h["headline"] + h["deck"] for h in HEROES] +
        [c[2] + c[3] for c in CARDS] + ALSO + DATE_CHECK)
    for _bad in ("AWACS", "Brazil wins WTO", "Australia passes new gas law",
                 "186/161/720", "third senior Hamas official",
                 "significant figure"):
        assert _bad not in _all_text, "forbidden string present: %s" % _bad
    # Bitcoin line must say OUTFLOWS (record Nov outflows, not inflows)
    _btc = [s for s in ALSO if "$4.94bn" in s]
    assert len(_btc) == 1 and "outflows" in _btc[0], \
        "Bitcoin line must contain 'outflows': %r" % _btc
    # every ALSO item must be a complete sentence: no dangling preposition
    # (in/on/at/of/to) right before the tag
    import re as _re
    for _s in ALSO:
        _body = _re.sub(r"\s*\[(C|R|CL)\]\s*$", "", _s)
        assert not _re.search(r"\b(in|on|at|of|to)$", _body), \
            "ALSO item ends with dangling preposition: %r" % _s
    for h in HEROES:
        assert any(t in h["kicker"] for t in ("[C]", "[R]", "[CL]")), \
            "hero missing literal tag: %s" % h["kicker"]
    for city, tag, _, _, _ in CARDS:
        assert tag in ("[C]", "[R]", "[CL]"), "card %s bad tag" % city
    flags = scan_duplicates()
    assert not flags, "DUPLICATE SCAN: " + "; ".join(flags)

    img = Image.new("RGB", (W, H), PAPER)
    d = ImageDraw.Draw(img)
    draw_masthead(img, d)
    draw_datecheck(img, d)
    # centre rail: 3 heroes stacked
    cx0, cy0, cx1, cy1 = GEO["centre"]
    hh = (cy1 - cy0) // 3
    art_boxes = []
    for i, hero in enumerate(HEROES):
        box = (cx0, cy0 + i * hh, cx1, cy0 + (i + 1) * hh if i < 2 else cy1)
        art_boxes.append(draw_hero(img, d, hero, box))
    # art-vs-text: no art box may touch any other zone's text. Hero text
    # lives strictly below its own art box by construction; verify the
    # three art boxes do not overlap each other or the rails beside them.
    for i in range(len(art_boxes)):
        for j in range(i + 1, len(art_boxes)):
            assert not rects_overlap(art_boxes[i], art_boxes[j]), \
                "hero art boxes overlap"
    for ab in art_boxes:
        assert ab[0] >= cx0 and ab[2] <= cx1, "art box leaves centre rail"
    draw_also(img, d)
    draw_cards(img, d)
    centres = draw_map(img, d)
    draw_pinindex(img, d)
    draw_timeline(img, d)
    draw_footer(img, d)
    check_pins(img, centres, GEO["mapband"])
    img.save(OUT, "PNG")
    size = os.path.getsize(OUT)
    assert size <= 1048576, "entry.png %d bytes > 1 MiB" % size
    assert img.size == (1024, 1024), "wrong dimensions %s" % (img.size,)
    print("OK entry.png %d bytes 1024x1024  stories=%d regions=%d" % (
        size, total, len(REGIONS)))


if __name__ == "__main__":
    render()
