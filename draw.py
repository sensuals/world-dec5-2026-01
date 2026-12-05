#!/usr/bin/env python3
"""Render the Saturday 5 December 2026 world-news broadsheet to entry.png.

Deterministic Pillow renderer: story data lives in STORIES below, the press
(engine) draws masthead, hero, map, 12 cards, also-list, date-check box and
footer on a fixed 1024x1024 grid. Output is palette-256 PNG without dither.
Run twice: both runs must produce identical bytes.
"""
from PIL import Image, ImageDraw, ImageFont

W = H = 1024
CREAM = (246, 240, 226)
WHITE = (255, 255, 255)
INK = (28, 28, 28)
NAVY = (18, 38, 63)
RED = (166, 43, 37)
GREY = (105, 105, 105)
GOLD = (214, 178, 94)
TEAL = (31, 122, 110)
AMBER = (183, 121, 31)
GREEN = (30, 122, 60)
SKY = (174, 205, 224)
SAND = (232, 214, 175)
PINK = (250, 231, 227)

FD = "/usr/share/fonts/truetype/"
SERIF_B = FD + "liberation/LiberationSerif-Bold.ttf"
SERIF_BI = FD + "liberation/LiberationSerif-BoldItalic.ttf"
SANS = FD + "liberation/LiberationSans-Regular.ttf"
SANS_B = FD + "liberation/LiberationSans-Bold.ttf"
COND_B = FD + "noto/NotoSans-CondensedExtraBold.ttf"
BLACK = FD + "noto/NotoSans-Black.ttf"

STATUS_COLORS = {
    "CONFIRMED": GREEN,
    "OFFICIAL": NAVY,
    "REPORTED": AMBER,
    "CLAIM": RED,
    "FORECAST": (110, 84, 160),
}

# ---------------------------------------------------------------------------
# Story bank: Saturday 5 December 2026. Every story carries an outlet and a
# 5 December date (occurred or first reported that day, any time zone).
# ---------------------------------------------------------------------------
DATE_LINE = "Saturday 5 December 2026"
SUBHEAD = "Kyiv struck again - Hormuz mine claims - Taiwan certifies its vote"

# Six finals for the numbers strip: (value, label)
STRIP = [
    ("2+ / 11+", "KYIV KILLED / WOUNDED"),
    ("$90.66", "BRENT FRI SETTLE"),
    ("11-10-1", "TAIWAN KMT-DPP-IND"),
    ("570+", "GAZA MENINGITIS CASES"),
    ("6,000+", "FLED TO BURUNDI"),
    ("7,297", "S&P 500 FRI CLOSE"),
]

TIMELINE = [
    ("00:00", "Trump Reagan Forum"),
    ("00:05", "3,187 weather alerts"),
    ("05:05", "Moon-Venus closest"),
    ("08:20", "WBBL final"),
    ("10:30", "Sevens Fiji v NZ"),
    ("19:00", "Hasan execution set"),
]

HERO = {
    "kicker": "UKRAINE - WAR",
    "status": "CONFIRMED",
    "headline": "Ballistic missiles hit Kyiv again: at least 2 killed",
    "hardline": "Fri night Kyiv time, toll reported Sat 02:49 WIB - at least 11 wounded",
    "why": "Kyiv was struck on four straight days to Friday; Wed-Thu tolls already "
           "reached at least 28, and NATO allies split over shootdowns.",
    "source": "Sat 5 Dec - Reuters, NRK",
    "chart": [("Wed 2 Dec", 24), ("Thu 3 Dec mall", 4), ("Fri night", 2)],
    "chart_note": "Kyiv deaths by day: 24 + 4 + 2 = at least 30 in 3 days",
}

# Cards 2-13: n, place, kicker, status, headline, detail (1 line), source,
# scene kind, map pin (x, y) in map box coordinates 0..1
CARDS = [
    (2, "Strait of Hormuz", "ENERGY - SHIPPING", "CLAIM",
     "Iran says 3 more tankers hit mines",
     "3 more claimed; 6 in 4 days, 0 named",
     "Sat 5 Dec - Reuters, IRGC", "ship", (0.62, 0.34)),
    (3, "Gaza", "MIDDLE EAST - CEASEFIRE", "REPORTED",
     "Gaza force in 30-60 days, board head says",
     "500 troops; 2m in 40% of Gaza",
     "Sat 5 Dec - AP", "tent", (0.575, 0.36)),
    (4, "Oil markets", "ENERGY - MARKETS", "CONFIRMED",
     "Brent settles $90.66, down $5 on the week",
     "WTI $82.33; Hormuz 53%",
     "Fri close, Sat papers - DJ, OilPrice", "chart", (0.60, 0.40)),
    (5, "Taipei, Taiwan", "ASIA - ELECTIONS", "CONFIRMED",
     "Taiwan certifies vote: KMT 11, DPP 10 of 22",
     "11+10+1=22; margins 357, 173",
     "Sat 5 Dec - CEC, AsiaToday", "ballot", (0.82, 0.38)),
    (6, "Moscow / Paris", "EUROPE - DIPLOMACY", "CONFIRMED",
     "Envoys summoned in fake-transcript row",
     "16 Oct call; to 2029; 0 audio",
     "Sat 5 Dec - Reuters, Guardian", "parliament", (0.53, 0.22)),
    (7, "Gaza City", "HEALTH - GAZA", "CONFIRMED",
     "WHO: 570+ meningitis cases, 3 deaths",
     "Suspected; 70%+ under 1; up 4x",
     "Sat 5 Dec - WHO, Petra", "health", (0.565, 0.375)),
    (8, "Uvira, DR Congo", "AFRICA - CONFLICT", "REPORTED",
     "Rebels advance on Uvira, thousands flee",
     "Luvungi fell Mon; 100+ groups",
     "Sat 5 Dec - AP", "wave", (0.52, 0.55)),
    (9, "Simi Valley, USA", "AMERICAS - POLITICS", "REPORTED",
     "Trump keynotes Reagan Forum, first sitting president",
     "13th forum; $1.5tn request",
     "Sat 5 Dec - AP", "podium", (0.13, 0.30)),
    (10, "Wall Street, USA", "AMERICAS - MARKETS", "REPORTED",
     "Stocks close down: S&P 7,297, Nasdaq -2.37%",
     "Dow 50,761; Nvidia -7.81%",
     "Fri close reported Sat - AP", "chart", (0.20, 0.30)),
    (11, "Zaporizhzhia, Ukraine", "EUROPE - NUCLEAR", "FORECAST",
     "Truce proposed at Zaporizhzhia plant",
     "Line down 25 Nov; 28th diesel",
     "Sat 5 Dec - ISW, Rosatom", "atom", (0.555, 0.25)),
    (12, "Terre Haute, USA", "AMERICAS - JUSTICE", "FORECAST",
     "First US military execution since 1961",
     "19:00 UTC; 13 killed 2009",
     "Sat 5 Dec - AP", "gavel", (0.19, 0.32)),
    (13, "Reko Diq, Pakistan", "ASIA - SECURITY", "REPORTED",
     "Militants seize hostages at Reko Diq mine",
     "Officials: 3-4 held; BLF claims 20+",
     "Sat 5 Dec - Reuters, CNN", "mountain", (0.66, 0.36)),
]

MAP_LABELS = [
    "1 Kyiv", "2 Hormuz", "3 Gaza", "4 Oil/Hormuz", "5 Taipei", "6 Moscow",
    "7 Gaza City", "8 Uvira", "9 Simi Valley", "10 New York", "11 Zaporizhzhia",
    "12 Terre Haute", "13 Reko Diq",
]

# Also-list 14-46: (place, text with number, outlet)
ALSO = [
    ("Sky", "Moon-Venus-Spica triangle; closest 05:05 UTC", "Astronomy"),
    ("Gambia", "Polls open: 1,146,474 voters, 7 candidates", "CDD"),
    ("Fiji", "M6.4 quake 10:15 FJT, 575 km deep, no tsunami", "USGS"),
    ("Sydney", "Heat eases: 28C Sat after 39C Fri (39-28=11)", "BOM"),
    ("Montevideo", "Mercosur 69th summit; Argentina presides", "Reuters"),
    ("Ipoh", "Malaysia-Singapore retreat; trade RM397.7bn", "MCI"),
    ("Sydney", "WBBL final today: Sixers v Scorchers", "Cricket.com.au"),
    ("Auckland", "FIBA U15 finals today: Australia v New Zealand", "FIBA"),
    ("Cape Town", "Sevens day 1: Fiji v NZ 10:30 UTC", "SuperSport"),
    ("New Delhi", "Narang takes IOA presidency, 2026-2030 term", "PTI"),
    ("Bitcoin", "Under $46,000 early Sat, about -13% in 24h", "CoinDesk"),
    ("Wall St", "OpenAI revenue about $50bn, 20% under target", "WSJ"),
    ("Paris", "Yellow Vests Acte VIII called Sat; RER B 3/4", "RATP"),
    ("London", "Funeral of Our Futures march 12:00 UTC", "Organisers"),
    ("World", "3,187 weather alerts at 00:05 UTC, 214 severe", "Aggregator"),
    ("Austria", "466 snow-ice alerts as snow spreads", "Aggregator"),
    ("Spain", "Saturday rain; DANA flood risk Sunday", "AEMET"),
    ("Nigeria", "Stablecoin deadline today; fines N100m+", "CBN"),
    ("Launch", "Falcon 9 NROL-132 window 19:48 UTC", "SpaceX"),
    ("Kpler", "MidEast total 18.9m bpd = 81% prewar", "Kpler"),
    ("EIA", "US crude stocks 422.2m bbl, up 3.287m", "EIA"),
    ("Singapore", "Tharman to Oman 6-8 Dec, first since 2009", "MFA"),
    ("Taiwan", "Nuclear referendum about 62% yes", "CEC"),
    ("Doha", "Hamas police arms first to hand over: Mladenov", "AP"),
    ("Burundi", "500+ returnees sought to go home Monday", "IOM"),
    ("Cebu", "Rotating water cuts warned Saturday", "Inquirer"),
    ("Soil", "World Soil Day: tackle compaction", "FAO"),
    ("UNICEF", "950,000 in flood zones, 400,000 extreme risk", "UNICEF"),
    ("UN", "India: 20 seafarers killed = 15 + 5", "BusinessLine"),
    ("Science", "PSTK block regresses mouse tumours (preclinical)", "Study"),
    ("Space", "Gaia hint: Proxima c at 5-6 Earth masses (claim)", "Gaia"),
    ("Tech", "Chrome to drop P-256 CA trust 15 Mar 2027", "Chrome"),
    ("California", "Human-agent law: human in 15 min from 2027", "State"),
]

DATE_CHECK = ("DATE CHECK - left out on purpose: US jobs Fri 4 Dec (-6,000) - Kyiv mall Thu 3 Dec (4 killed) - "
              "Kim home Fri 4 Dec - Sarov blast Thu 3 Dec (5 killed) - Papua toll Fri 4 Dec (62) - "
              "Putin-Modi Fri 4 Dec - India quota Thu 3 Dec - Nepal toll 2-3 Dec. None is dated 5 Dec.")

FOOTER_LEFT = ("CONFIRMED 2+ outlets agree - REPORTED toll moving - CLAIM one side, attributed - "
               "FORECAST scheduled, result due Sunday")
FOOTER_RIGHT = "times UTC - drawings made in code"


def font(path, size):
    return ImageFont.truetype(path, size)


def text_w(draw, s, fnt):
    return draw.textlength(s, font=fnt)


def fit_font(draw, s, path, size, max_w, min_size=11):
    """Largest size <= size whose width fits max_w (floor min_size)."""
    s_ = size
    while s_ > min_size and text_w(draw, s, font(path, s_)) > max_w:
        s_ -= 0.5
    return font(path, s_)


def wrap(draw, s, fnt, max_w, max_lines):
    words, lines, cur = s.split(), [], ""
    for w_ in words:
        trial = (cur + " " + w_).strip()
        if text_w(draw, trial, fnt) <= max_w or not cur:
            cur = trial
        else:
            lines.append(cur)
            cur = w_
            if len(lines) == max_lines:
                break
    if cur and len(lines) < max_lines:
        lines.append(cur)
    return lines[:max_lines]


def badge(draw, x, y, status):
    fnt = font(SANS_B, 11)
    w_ = int(text_w(draw, status, fnt)) + 10
    draw.rounded_rectangle([x, y, x + w_, y + 16], 3, fill=STATUS_COLORS[status])
    draw.text((x + 5, y + 2), status, font=fnt, fill=WHITE)
    return w_


def scene(draw, kind, x, y, w_, h_):
    """Flat code-drawn scene strip, no text inside."""
    draw.rectangle([x, y, x + w_, y + h_], fill=SKY)
    cx, cy = x + w_ // 2, y + h_ // 2
    if kind == "ship":
        draw.polygon([(cx - 70, cy + 8), (cx + 70, cy + 8), (cx + 52, cy + 20), (cx - 52, cy + 20)], fill=NAVY)
        draw.rectangle([cx - 8, cy - 16, cx + 8, cy + 8], fill=RED)
        for dx in (-46, -20, 22, 48):
            draw.line([cx + dx, cy + 24, cx + dx + 12, cy + 24], fill=TEAL, width=3)
        draw.ellipse([cx + 58, cy + 12, cx + 72, cy + 26], outline=RED, width=3)
    elif kind == "tent":
        draw.polygon([(cx - 60, cy + 18), (cx, cy - 16), (cx + 60, cy + 18)], fill=SAND)
        draw.polygon([(cx - 14, cy + 18), (cx, cy - 2), (cx + 14, cy + 18)], fill=NAVY)
        draw.line([x + 8, cy + 18, x + w_ - 8, cy + 18], fill=TEAL, width=3)
    elif kind == "chart":
        pts = [(cx - 70, cy - 12), (cx - 35, cy - 4), (cx, cy + 2), (cx + 35, cy + 10), (cx + 70, cy + 16)]
        draw.line(pts, fill=RED, width=4)
        for px, py in pts:
            draw.ellipse([px - 4, py - 4, px + 4, py + 4], fill=NAVY)
        draw.line([cx - 78, cy + 18, cx + 78, cy + 18], fill=NAVY, width=2)
    elif kind == "ballot":
        draw.rectangle([cx - 34, cy - 4, cx + 34, cy + 20], fill=NAVY)
        draw.rectangle([cx - 22, cy - 20, cx + 22, cy - 4], fill=WHITE, outline=NAVY)
        draw.line([cx - 10, cy - 12, cx - 2, cy - 6], fill=GREEN, width=3)
        draw.line([cx - 2, cy - 6, cx + 12, cy - 18], fill=GREEN, width=3)
    elif kind == "parliament":
        draw.rectangle([cx - 62, cy - 2, cx + 62, cy + 18], fill=NAVY)
        draw.polygon([(cx - 70, cy - 2), (cx, cy - 20), (cx + 70, cy - 2)], fill=RED)
        for dx in (-44, -22, 0, 22, 44):
            draw.rectangle([cx + dx - 4, cy + 2, cx + dx + 4, cy + 18], fill=WHITE)
    elif kind == "health":
        draw.ellipse([cx - 20, cy - 20, cx + 20, cy + 20], fill=WHITE, outline=RED, width=3)
        draw.rectangle([cx - 5, cy - 14, cx + 5, cy + 14], fill=RED)
        draw.rectangle([cx - 14, cy - 5, cx + 14, cy + 5], fill=RED)
    elif kind == "wave":
        for i, dx in enumerate((-60, -20, 20, 60)):
            draw.arc([cx + dx - 18, cy - 4, cx + dx + 18, cy + 20], 180, 360, fill=TEAL, width=4)
        draw.polygon([(cx - 8, cy - 18), (cx + 8, cy - 18), (cx, cy - 6)], fill=NAVY)
    elif kind == "podium":
        draw.rectangle([cx - 30, cy - 2, cx + 30, cy + 20], fill=NAVY)
        draw.ellipse([cx - 9, cy - 20, cx + 9, cy - 4], fill=SAND)
        draw.line([cx - 34, cy - 8, cx - 12, cy - 2], fill=INK, width=3)
    elif kind == "atom":
        draw.ellipse([cx - 6, cy - 6, cx + 6, cy + 6], fill=RED)
        for ang in (0, 60, 120):
            draw.ellipse([cx - 34, cy - 12, cx + 34, cy + 12], outline=NAVY, width=3)
        draw.line([cx - 34, cy + 12, cx + 34, cy - 12], fill=NAVY, width=2)
    elif kind == "gavel":
        draw.line([cx - 30, cy + 16, cx + 22, cy - 14], fill=NAVY, width=6)
        draw.rectangle([cx + 14, cy - 22, cx + 34, cy - 8], fill=RED)
        draw.rectangle([cx - 40, cy + 16, cx + 40, cy + 21], fill=NAVY)
    elif kind == "mountain":
        draw.polygon([(cx - 70, cy + 20), (cx - 24, cy - 18), (cx + 8, cy + 20)], fill=NAVY)
        draw.polygon([(cx - 6, cy + 20), (cx + 30, cy - 12), (cx + 70, cy + 20)], fill=RED)
        draw.polygon([(cx - 30, cy - 10), (cx - 24, cy - 18), (cx - 18, cy - 10)], fill=WHITE)
    elif kind == "globe":
        draw.ellipse([cx - 22, cy - 22, cx + 22, cy + 22], fill=TEAL)
        draw.arc([cx - 22, cy - 22, cx + 22, cy + 22], 0, 360, fill=NAVY, width=2)
        draw.line([cx - 22, cy, cx + 22, cy], fill=WHITE, width=2)
        draw.line([cx, cy - 22, cx, cy + 22], fill=WHITE, width=2)
    else:
        draw.ellipse([cx - 16, cy - 16, cx + 16, cy + 16], fill=GOLD)


def render():
    img = Image.new("RGB", (W, H), CREAM)
    d = ImageDraw.Draw(img)
    total = 1 + len(CARDS) + len(ALSO)
    regions = 12
    fields = 22

    # Masthead
    d.rectangle([0, 0, W, 26], fill=NAVY)
    d.text((10, 5), "THE WORLD ON ONE PAGE", font=font(SANS_B, 13), fill=WHITE)
    right = f"{total} STORIES DATED SAT 5 DEC 2026 - {regions} REGIONS"
    d.text((W - 10 - text_w(d, right, font(SANS_B, 12)), 6), right, font=font(SANS_B, 12), fill=WHITE)

    # Date + subhead
    fdate = fit_font(d, DATE_LINE, SERIF_B, 54, 1000)
    d.text(((W - text_w(d, DATE_LINE, fdate)) / 2, 30), DATE_LINE, font=fdate, fill=NAVY)
    fsub = fit_font(d, SUBHEAD, SERIF_BI, 18, 1000)
    d.text(((W - text_w(d, SUBHEAD, fsub)) / 2, 88), SUBHEAD, font=fsub, fill=RED)

    # Timeline
    d.rectangle([8, 108, 1016, 130], fill=NAVY)
    d.text((14, 112), "SATURDAY IN UTC", font=font(SANS_B, 12), fill=GOLD)
    tx = 150
    for t_, label in TIMELINE:
        s = f"{t_} {label}"
        fnt = font(SANS_B, 11.5)
        d.text((tx, 113), s, font=fnt, fill=WHITE)
        tx += int(text_w(d, s, fnt)) + 18

    # Numbers strip: six finals
    sx = 8
    for val, lab in STRIP:
        d.rectangle([sx, 134, sx + 164, 158], fill=WHITE, outline=NAVY)
        fv = font(BLACK, 14)
        d.text((sx + 6, 135), val, font=fv, fill=RED)
        fl = fit_font(d, lab, SANS_B, 8.5, 152, min_size=7.5)
        d.text((sx + 6, 150), lab, font=fl, fill=NAVY)
        sx += 168

    # Hero
    hx0, hy0, hx1, hy1 = 8, 162, 716, 344
    d.rectangle([hx0, hy0, hx1, hy1], fill=WHITE, outline=NAVY)
    # hero visual: deaths-by-day bars (counted)
    vx0, vy0, vx1, vy1 = hx0 + 8, hy0 + 8, hx0 + 252, hy1 - 8
    d.rectangle([vx0, vy0, vx1, vy1], fill=SKY)
    maxv = max(v for _, v in HERO["chart"])
    fn = fit_font(d, HERO["chart_note"], SANS_B, 11, vx1 - vx0 - 8)
    for i, line in enumerate(wrap(d, HERO["chart_note"], fn, vx1 - vx0 - 8, 2)):
        d.text((vx0 + 4, vy0 + 2 + i * 13), line, font=fn, fill=NAVY)
    bw = 52
    bx = vx0 + 22
    for lab, val in HERO["chart"]:
        bh = int((vy1 - vy0 - 92) * val / maxv)
        d.rectangle([bx, vy1 - 34 - bh, bx + bw, vy1 - 34], fill=RED if val == maxv else NAVY)
        fv = font(BLACK, 16)
        d.text((bx + (bw - text_w(d, str(val), fv)) / 2, vy1 - 34 - bh - 20), str(val), font=fv, fill=NAVY)
        fl = fit_font(d, lab, SANS_B, 10, bw + 18, min_size=8)
        d.text((bx + (bw - text_w(d, lab, fl)) / 2, vy1 - 28), lab, font=fl, fill=INK)
        bx += bw + 18
    # hero text
    tx0 = hx0 + 268
    tw = hx1 - tx0 - 10
    d.text((tx0, hy0 + 8), "#1  " + HERO["kicker"], font=font(SANS_B, 13), fill=RED)
    badge(d, hx1 - 108, hy0 + 8, HERO["status"])
    fh = font(COND_B, 30)
    lines = wrap(d, HERO["headline"], fh, tw, 3)
    yy = hy0 + 30
    for line in lines:
        d.text((tx0, yy), line, font=fh, fill=INK)
        yy += 32
    fh2 = fit_font(d, HERO["hardline"], SANS_B, 13.5, tw)
    for line in wrap(d, HERO["hardline"], fh2, tw, 2):
        d.text((tx0, yy + 2), line, font=fh2, fill=RED)
        yy += 16
    d.text((tx0, yy + 6), "WHY IT MATTERS", font=font(SANS_B, 12), fill=NAVY)
    fw = font(SANS, 13)
    for i, line in enumerate(wrap(d, HERO["why"], fw, tw, 3)):
        d.text((tx0, yy + 22 + i * 16), line, font=fw, fill=INK)
    d.text((tx0, hy1 - 20), HERO["source"], font=font(SANS_B, 12), fill=GREY)

    # Map
    mx0, my0, mx1, my1 = 724, 162, 1016, 344
    d.rectangle([mx0, my0, mx1, my1], fill=WHITE, outline=NAVY)
    d.text((mx0 + 8, my0 + 4), "WHERE IT HAPPENED", font=font(SANS_B, 13), fill=NAVY)
    d.text((mx0 + 8, my0 + 20), "pins = story numbers", font=font(SANS, 11), fill=GREY)
    gx0, gy0, gx1, gy1 = mx0 + 8, my0 + 36, mx1 - 8, my0 + 100
    d.rectangle([gx0, gy0, gx1, gy1], fill=(225, 238, 245))
    # crude continents
    d.polygon([(gx0 + 18, gy0 + 14), (gx0 + 86, gy0 + 8), (gx0 + 96, gy0 + 34), (gx0 + 62, gy0 + 52), (gx0 + 30, gy0 + 44)], fill=SAND)
    d.polygon([(gx0 + 62, gy0 + 52), (gx0 + 92, gy0 + 56), (gx0 + 84, gy0 + 78), (gx0 + 66, gy0 + 70)], fill=SAND)
    d.polygon([(gx0 + 132, gy0 + 16), (gx0 + 196, gy0 + 10), (gx0 + 250, gy0 + 22), (gx0 + 238, gy0 + 48), (gx0 + 170, gy0 + 44), (gx0 + 140, gy0 + 34)], fill=SAND)
    d.polygon([(gx0 + 148, gy0 + 40), (gx0 + 178, gy0 + 42), (gx0 + 172, gy0 + 68), (gx0 + 152, gy0 + 62)], fill=SAND)
    d.polygon([(gx0 + 236, gy0 + 56), (gx0 + 262, gy0 + 58), (gx0 + 256, gy0 + 74), (gx0 + 240, gy0 + 70)], fill=SAND)
    pin_spread = {1: (0.52, 0.20), 6: (0.60, 0.13), 11: (0.555, 0.31), 3: (0.545, 0.42),
                  7: (0.575, 0.50), 2: (0.64, 0.38), 4: (0.68, 0.48), 13: (0.70, 0.30),
                  9: (0.09, 0.28), 12: (0.19, 0.20), 10: (0.25, 0.34)}
    pins = [(c[0], *pin_spread.get(c[0], c[8])) for c in [(1,)] ] if False else \
        [(1, *pin_spread[1])] + [(c[0], *pin_spread.get(c[0], c[8])) for c in CARDS]
    for n, px, py in pins:
        cx = gx0 + px * (gx1 - gx0)
        cy = gy0 + py * (gy1 - gy0)
        d.ellipse([cx - 8, cy - 8, cx + 8, cy + 8], fill=RED, outline=WHITE)
        fn2 = font(SANS_B, 10)
        d.text((cx - text_w(d, str(n), fn2) / 2, cy - 6), str(n), font=fn2, fill=WHITE)
    ly = my0 + 104
    for i in range(0, len(MAP_LABELS), 2):
        d.text((mx0 + 8, ly), MAP_LABELS[i], font=font(SANS_B, 10), fill=INK)
        if i + 1 < len(MAP_LABELS):
            d.text((mx0 + 148, ly), MAP_LABELS[i + 1], font=font(SANS_B, 10), fill=INK)
        ly += 11

    # Cards 2-13
    cols_x = [8, 262, 516, 770]
    rows_y = [350, 502, 654]
    cw, ch = 246, 148
    for idx, c in enumerate(CARDS):
        n, place, kicker, status, headline, detail, source, kind, _pin = c
        x = cols_x[idx % 4]
        y = rows_y[idx // 4]
        d.rectangle([x, y, x + cw, y + ch], fill=WHITE, outline=NAVY)
        scene(d, kind, x + 1, y + 1, cw - 2, 40)
        d.ellipse([x + 6, y + 44, x + 28, y + 66], fill=NAVY)
        fn3 = font(SANS_B, 12)
        d.text((x + 17 - text_w(d, str(n), fn3) / 2, y + 48), str(n), font=fn3, fill=WHITE)
        bw_ = badge(d, x + cw - 8 - (int(text_w(d, status, font(SANS_B, 11))) + 10), y + 44, status)
        fk = fit_font(d, kicker, SANS_B, 10, cw - 44 - bw_ - 12, min_size=8.5)
        d.text((x + 33, y + 46), kicker, font=fk, fill=RED)
        fh3 = font(COND_B, 22)
        lines = wrap(d, headline, fh3, cw - 14, 2)
        yy = y + 64
        for line in lines:
            d.text((x + 7, yy), line, font=fh3, fill=INK)
            yy += 23
        fd3 = fit_font(d, detail, SANS_B, 12, cw - 14, min_size=10.5)
        assert text_w(d, detail, fd3) <= cw - 14, f"card {n} detail overflow"
        d.text((x + 7, y + ch - 33), detail, font=fd3, fill=RED)
        d.text((x + 7, y + ch - 17), source, font=font(SANS, 10.5), fill=GREY)

    # Also-list
    ay = 806
    d.text((8, ay), "ALSO ON SATURDAY 5 DECEMBER", font=font(SANS_B, 14), fill=NAVY)
    sub = f"{len(ALSO)} more dated stories - fixtures today, results Sunday"
    d.text((1016 - text_w(d, sub, font(SANS, 11.5)), ay + 2), sub, font=font(SANS, 11.5), fill=GREY)
    cols = [8, 348, 688]
    per = 11
    for i, (place, text, outlet) in enumerate(ALSO):
        col = i // per
        row = i % per
        x = cols[col]
        y = ay + 20 + row * 13.4
        num = 14 + i
        s = f"{place}: {text} ({outlet})"
        fnt = fit_font(d, s, SANS, 11.5, 328 - 26, min_size=10)
        d.text((x, y), str(num), font=font(SANS_B, 11.5), fill=RED)
        assert text_w(d, s, fnt) <= 328 - 26, f"also {num} overflow: {s}"
        d.text((x + 26, y), s, font=fnt, fill=INK)

    # Date check
    d.rectangle([8, 973, 1016, 999], fill=PINK, outline=RED)
    fdc = fit_font(d, DATE_CHECK, SANS_B, 11.5, 996, min_size=9.5)
    lines = wrap(d, DATE_CHECK, fdc, 996, 2)
    for i, line in enumerate(lines):
        d.text((14, 977 + i * 13), line, font=fdc, fill=INK)

    # Footer
    d.rectangle([0, 1002, W, 1024], fill=NAVY)
    d.text((10, 1007), FOOTER_LEFT, font=font(SANS, 11), fill=WHITE)
    d.text((W - 10 - text_w(d, FOOTER_RIGHT, font(SANS, 11)), 1007), FOOTER_RIGHT, font=font(SANS, 11), fill=GOLD)

    pal = img.convert("P", palette=Image.ADAPTIVE, colors=256)
    pal.save("entry.png", optimize=True)
    print(f"entry.png written: {total} stories")


if __name__ == "__main__":
    render()
