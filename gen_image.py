"""Museum gallery wall renderer for news-image-20261203 (@usopselaluhoki).

One Day on Earth — the gallery, 3 December 2026.
Every story is a framed exhibit on a warm gallery wall: a small flat
painting on top, a brass museum placard underneath (title + one-line
caption + region tag). The biggest story of the day — Warren Buffett's
death at 96 — gets the largest central frame.

Deterministic: fixed layout, fixed colours, no randomness, no network.
Output: 1024x1024 PNG, well under 1 MiB.
"""
import os
from PIL import Image, ImageDraw, ImageFont

W, H = 1024, 1024
FONT_DIR = "/usr/share/fonts/truetype/dejavu"

SERIF_B = os.path.join(FONT_DIR, "DejaVuSerif-Bold.ttf")
SANS_B = os.path.join(FONT_DIR, "DejaVuSans-Bold.ttf")
SANS = os.path.join(FONT_DIR, "DejaVuSans.ttf")


def font(path, size):
    return ImageFont.truetype(path, size)


def wrap(d, text, fnt, max_w):
    """Greedy word wrap; returns a list of lines that fit max_w."""
    words = text.split()
    lines, cur = [], ""
    for word in words:
        trial = (cur + " " + word).strip()
        if d.textlength(trial, font=fnt) <= max_w:
            cur = trial
        else:
            if cur:
                lines.append(cur)
            cur = word
    if cur:
        lines.append(cur)
    return lines


def fit_lines(d, text, fnt_path, size, max_w, max_lines):
    """Shrink the font until the text fits in max_lines; truncate with ..."""
    while size >= 7:
        fnt = font(fnt_path, size)
        lines = wrap(d, text, fnt, max_w)
        if len(lines) <= max_lines:
            return fnt, lines
        size -= 1
    fnt = font(fnt_path, 7)
    lines = wrap(d, text, fnt, max_w)[:max_lines]
    if lines:
        lines[-1] = lines[-1][: max(0, len(lines[-1]) - 3)] + "..."
    return fnt, lines


# ---------------------------------------------------------------- scenes
def scene_portrait(d, x0, y0, x1, y1, bg, fg):
    d.rectangle([x0, y0, x1, y1], fill=bg)
    cx = (x0 + x1) // 2
    cy = (y0 + y1) // 2
    r = (y1 - y0) // 4
    d.ellipse([cx - r, cy - r - 4, cx + r, cy + r - 4], fill=fg)
    d.pieslice([cx - 2 * r, cy + r - 6, cx + 2 * r, y1 + r], 180, 360, fill=fg)


def scene_building(d, x0, y0, x1, y1, bg, fg):
    d.rectangle([x0, y0, x1, y1], fill=bg)
    bw = (x1 - x0) // 4
    for i, hh in enumerate((0.62, 0.85, 0.5)):
        bx = x0 + 6 + i * (bw + 4)
        by = y1 - int((y1 - y0) * hh)
        d.rectangle([bx, by, bx + bw, y1], fill=fg)
        for wy in range(by + 5, y1 - 4, 8):
            for wx in range(bx + 4, bx + bw - 3, 8):
                d.rectangle([wx, wy, wx + 3, wy + 3], fill=bg)


def scene_chart(d, x0, y0, x1, y1, bg, fg, up=True):
    d.rectangle([x0, y0, x1, y1], fill=bg)
    d.line([x0 + 5, y1 - 6, x1 - 5, y1 - 6], fill=fg, width=2)
    d.line([x0 + 5, y0 + 5, x0 + 5, y1 - 6], fill=fg, width=2)
    n = 6
    pts = []
    for i in range(n):
        px = x0 + 8 + i * (x1 - x0 - 16) // (n - 1)
        frac = i / (n - 1)
        py = y0 + 8 + int((y1 - y0 - 16) * ((1 - frac) if up else frac))
        if i == 3:
            py += 5 if up else -5
        pts.append((px, py))
    d.line(pts, fill=(178, 34, 34), width=3)
    for px, py in pts:
        d.ellipse([px - 2, py - 2, px + 2, py + 2], fill=(178, 34, 34))


def scene_quake(d, x0, y0, x1, y1, bg, fg):
    d.rectangle([x0, y0, x1, y1], fill=bg)
    mid = (y0 + y1) // 2
    d.line([x0, mid, x1, mid], fill=fg, width=2)
    pts = [(x0 + 4, mid)]
    x, y = x0 + 4, mid
    step = (x1 - x0 - 8) // 7
    for i in range(7):
        x += step
        y = mid + (10 if i % 2 == 0 else -10)
        pts.append((x, y))
    d.line(pts, fill=(60, 30, 20), width=3)
    d.rectangle([x0 + 10, mid - 22, x0 + 26, mid], fill=fg)
    d.rectangle([x1 - 30, mid - 16, x1 - 12, mid], fill=fg)


def scene_sea(d, x0, y0, x1, y1, bg, fg):
    d.rectangle([x0, y0, x1, y1], fill=bg)
    d.ellipse([x1 - 26, y0 + 4, x1 - 8, y0 + 22], fill=(255, 214, 120))
    for k, yy in enumerate((0.45, 0.65, 0.85)):
        y = y0 + int((y1 - y0) * yy)
        pts = []
        for i in range(13):
            px = x0 + i * (x1 - x0) // 12
            py = y + (4 if i % 2 == 0 else -4)
            pts.append((px, py))
        d.line(pts, fill=fg, width=2)


def scene_space(d, x0, y0, x1, y1, bg, fg):
    d.rectangle([x0, y0, x1, y1], fill=bg)
    stars = [(0.15, 0.2), (0.35, 0.12), (0.6, 0.25), (0.8, 0.15),
             (0.25, 0.55), (0.7, 0.6), (0.9, 0.45), (0.45, 0.4)]
    for fx, fy in stars:
        sx = x0 + int((x1 - x0) * fx)
        sy = y0 + int((y1 - y0) * fy)
        d.ellipse([sx - 1, sy - 1, sx + 1, sy + 1], fill=(255, 255, 255))
    cx = (x0 + x1) // 2
    cy = (y0 + y1) // 2
    r = (y1 - y0) // 4
    d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=fg)
    d.ellipse([cx - r // 2, cy - r // 2, cx, cy], fill=bg)


def scene_court(d, x0, y0, x1, y1, bg, fg):
    d.rectangle([x0, y0, x1, y1], fill=bg)
    d.rectangle([x0 + 6, y0 + 6, x1 - 6, y0 + 12], fill=fg)
    d.rectangle([x0 + 6, y1 - 8, x1 - 6, y1 - 2], fill=fg)
    for i in range(3):
        cx = x0 + 14 + i * ((x1 - x0 - 28) // 2)
        d.rectangle([cx - 3, y0 + 13, cx + 3, y1 - 9], fill=fg)


def scene_crowd(d, x0, y0, x1, y1, bg, fg):
    d.rectangle([x0, y0, x1, y1], fill=bg)
    cols = [(178, 34, 34), (34, 90, 140), (200, 140, 40), (60, 120, 70)]
    n = 5
    for i in range(n):
        cx = x0 + 10 + i * (x1 - x0 - 20) // (n - 1)
        cy = y0 + (y1 - y0) // 3
        c = cols[i % len(cols)]
        d.ellipse([cx - 5, cy - 5, cx + 5, cy + 5], fill=c)
        d.rectangle([cx - 7, cy + 6, cx + 7, y1 - 4], fill=c)


def scene_oil(d, x0, y0, x1, y1, bg, fg):
    d.rectangle([x0, y0, x1, y1], fill=bg)
    d.ellipse([x0 + 6, y0 + 4, x0 + 20, y0 + 18], fill=(255, 200, 80))
    cx = (x0 + x1) // 2
    d.polygon([(cx - 14, y1 - 4), (cx + 14, y1 - 4), (cx + 4, y0 + 10),
               (cx - 4, y0 + 10)], outline=fg, width=2)
    d.line([cx - 14, y1 - 4, cx + 4, y0 + 10], fill=fg, width=2)
    d.line([cx + 14, y1 - 4, cx - 4, y0 + 10], fill=fg, width=2)
    d.line([x0, y1 - 4, x1, y1 - 4], fill=fg, width=2)


def scene_vote(d, x0, y0, x1, y1, bg, fg):
    d.rectangle([x0, y0, x1, y1], fill=bg)
    bx0, by0 = x0 + (x1 - x0) // 4, y0 + (y1 - y0) // 3
    bx1, by1 = x1 - (x1 - x0) // 4, y1 - 5
    d.rectangle([bx0, by0, bx1, by1], fill=fg)
    d.rectangle([bx0 + 6, by0 + 4, bx1 - 6, by0 + 8], fill=bg)
    d.line([(bx0 + 6, by0 - 8), (bx0 + 14, by0 + 2), (bx1 - 4, by0 - 14)],
           fill=(34, 139, 34), width=3)


def scene_storm(d, x0, y0, x1, y1, bg, fg):
    d.rectangle([x0, y0, x1, y1], fill=bg)
    cx = (x0 + x1) // 2
    cy = y0 + (y1 - y0) // 3
    for dx, r in ((-14, 10), (0, 13), (14, 10)):
        d.ellipse([cx + dx - r, cy - r, cx + dx + r, cy + r], fill=fg)
    for i in range(5):
        rx = x0 + 10 + i * (x1 - x0 - 20) // 4
        d.line([rx, cy + 14, rx - 4, y1 - 4], fill=(90, 140, 190), width=2)


def scene_globe(d, x0, y0, x1, y1, bg, fg):
    d.rectangle([x0, y0, x1, y1], fill=bg)
    cx = (x0 + x1) // 2
    cy = (y0 + y1) // 2
    r = (y1 - y0) // 3
    d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=fg)
    d.ellipse([cx - r // 2, cy - r, cx + r // 2, cy + r], outline=bg, width=2)
    d.line([cx - r, cy, cx + r, cy], fill=bg, width=2)
    d.ellipse([cx - r, cy - r, cx + r, cy + r], outline=(255, 255, 255), width=2)


def scene_film(d, x0, y0, x1, y1, bg, fg):
    d.rectangle([x0, y0, x1, y1], fill=bg)
    d.rectangle([x0 + 8, y0 + 8, x1 - 8, y1 - 6], outline=fg, width=2)
    for i in range(4):
        sx = x0 + 10 + i * 12
        d.line([sx, y0 + 9, sx + 6, y0 + 15], fill=fg, width=2)
    cx = (x0 + x1) // 2
    cy = (y0 + y1) // 2 + 3
    d.polygon([(cx - 6, cy - 8), (cx - 6, cy + 8), (cx + 8, cy)], fill=fg)


def scene_bread(d, x0, y0, x1, y1, bg, fg):
    d.rectangle([x0, y0, x1, y1], fill=bg)
    cx = (x0 + x1) // 2
    cy = (y0 + y1) // 2
    rx, ry = (x1 - x0) // 3, (y1 - y0) // 4
    d.ellipse([cx - rx, cy - ry, cx + rx, cy + ry], fill=fg)
    for dx in (-10, 0, 10):
        d.line([cx + dx - 3, cy - 6, cx + dx + 3, cy + 6],
               fill=(120, 70, 20), width=2)


def scene_sport(d, x0, y0, x1, y1, bg, fg):
    d.rectangle([x0, y0, x1, y1], fill=bg)
    cx = (x0 + x1) // 2
    cy = (y0 + y1) // 2
    r = (y1 - y0) // 3
    d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=(255, 255, 255))
    d.ellipse([cx - 4, cy - 4, cx + 4, cy + 4], fill=(30, 30, 30))
    d.line([cx - r, cy, cx - 4, cy], fill=(30, 30, 30), width=2)
    d.line([cx + r, cy, cx + 4, cy], fill=(30, 30, 30), width=2)


def scene_sun(d, x0, y0, x1, y1, bg, fg):
    d.rectangle([x0, y0, x1, y1], fill=bg)
    cx = (x0 + x1) // 2
    cy = y0 + (y1 - y0) // 3
    r = (y1 - y0) // 5
    d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=(255, 190, 60))
    d.line([x0, y1 - 6, x1, y1 - 6], fill=fg, width=2)
    for i, dx in enumerate((-16, 0, 16)):
        d.line([cx + dx, y1 - 6, cx + dx + (5 if i % 2 else -5), y1 - 14],
               fill=fg, width=2)


SCENES = {
    "portrait": scene_portrait, "building": scene_building,
    "chart": scene_chart, "quake": scene_quake, "sea": scene_sea,
    "space": scene_space, "court": scene_court, "crowd": scene_crowd,
    "oil": scene_oil, "vote": scene_vote, "storm": scene_storm,
    "globe": scene_globe, "film": scene_film, "bread": scene_bread,
    "sport": scene_sport, "sun": scene_sun,
}

# ------------------------------------------------------------- stories
# (title, caption, scene, bg, fg, region) — all dated 3 December 2026.
STORIES = [
    ("Warren Buffett dies at 96",
     "Berkshire announces the Oracle of Omaha died peacefully; tributes pour in worldwide.",
     "portrait", (42, 58, 92), (232, 200, 106), "GLOBAL"),
    ("Kim Jong Un in Beijing",
     "First state visit to China in 15 years; Xi Jinping hosts North Korea's ruler.",
     "building", (140, 40, 40), (240, 210, 140), "ASIA"),
    ("Spain swings right",
     "PP and Vox lead the polls; PM Sanchez resigns as PSOE party leader.",
     "vote", (150, 40, 40), (250, 220, 90), "EUROPE"),
    ("Fourth tanker hit by mine",
     "IRGC: two more tankers struck mines; Brent tops $96, gold $3,661 an ounce.",
     "oil", (30, 60, 70), (255, 190, 80), "MIDEAST"),
    ("Nvidia on Capitol Hill",
     "Huang returns to Congress; top lawyer grilled over AI chips reaching China.",
     "chart", (20, 90, 60), (230, 240, 230), "USA"),
    ("Germany's space shield",
     "Berlin plans a \u20ac6.7bn space defence package for the armed forces.",
     "space", (18, 24, 48), (150, 200, 255), "EUROPE"),
    ("Lithuania guards border",
     "Extra troops sent to the Kaliningrad border over provocations and hybrid threats.",
     "building", (60, 90, 60), (230, 230, 210), "EUROPE"),
    ("Poland stands ready",
     "Warsaw ready to send troops to the Baltic states without waiting for NATO.",
     "building", (150, 60, 50), (245, 235, 210), "EUROPE"),
    ("France forces budget",
     "PM Lecornu moves to pass the 2027 budget without a parliamentary vote.",
     "court", (40, 60, 110), (230, 220, 180), "EUROPE"),
    ("UK sanctions Russia",
     "16 entities and one person sanctioned, incl. satellite firm Bureau 1440.",
     "chart", (30, 50, 90), (220, 230, 245), "EUROPE"),
    ("Cyprus joins Schengen",
     "EU approves Greek Cyprus joining the Schengen area.",
     "globe", (30, 90, 130), (220, 235, 245), "EUROPE"),
    ("Settler outposts razed",
     "Israel demolishes six Jewish settler outposts in a rare West Bank crackdown.",
     "building", (120, 90, 50), (240, 225, 190), "MIDEAST"),
    ("UN: war crimes",
     "UN report says Israel committed war crimes in Lebanon.",
     "court", (70, 40, 60), (235, 220, 210), "MIDEAST"),
    ("Gaza clinic strike",
     "Two MSF staff killed in an Israeli strike on a Gaza clinic.",
     "crowd", (110, 50, 45), (240, 225, 210), "MIDEAST"),
    ("Syria aid cleared",
     "Trump clears Syria to receive US military assistance.",
     "building", (50, 70, 110), (230, 225, 200), "MIDEAST"),
    ("UAE quits Sudan talks",
     "UAE pulls out of the Quad mediation as efforts to end the war falter.",
     "crowd", (90, 70, 40), (240, 225, 190), "MIDEAST"),
    ("Beirut protests",
     "Hezbollah supporters protest for a second evening in Beirut.",
     "crowd", (60, 60, 90), (235, 225, 200), "MIDEAST"),
    ("Rubio's warning",
     "Rubio warns the Russia-Ukraine war could spill over with 'unimaginable' dangers.",
     "portrait", (40, 55, 85), (220, 210, 180), "GLOBAL"),
    ("China's ASAT test",
     "Pentagon confirms China tested an anti-satellite weapon in low orbit.",
     "space", (18, 24, 48), (255, 200, 90), "ASIA"),
    ("Myanmar bus crash",
     "Bus crash kills at least 24, including students and staff.",
     "crowd", (100, 60, 40), (240, 230, 210), "ASIA"),
    ("Thaksin acquitted",
     "Appeals court upholds ex-PM Thaksin's royal-defamation acquittal.",
     "court", (50, 80, 90), (230, 225, 200), "ASIA"),
    ("OPEC+ ends in limbo",
     "Meeting ends with no 2027 targets; Iraq weighs freezing its membership.",
     "oil", (40, 50, 60), (255, 200, 90), "MIDEAST"),
    ("Drug boat struck",
     "US military strikes a suspected drug boat in the Caribbean; six killed.",
     "sea", (20, 70, 110), (220, 235, 245), "AMERICAS"),
    ("Mexico quake 6.8",
     "Magnitude 6.8 quake rattles southern Mexico; Pemex shuts a refinery.",
     "quake", (120, 70, 40), (245, 235, 210), "AMERICAS"),
    ("Alaska quake 7.5",
     "Magnitude 7.5 quake near the Aleutians triggers a tsunami warning.",
     "quake", (30, 80, 100), (235, 240, 240), "AMERICAS"),
    ("LA flood warning",
     "Life-threatening flash floods warned as a winter storm nears California.",
     "storm", (70, 90, 110), (220, 230, 240), "USA"),
    ("Epstein files vote",
     "House votes 419-4 to force disclosure of more Epstein documents.",
     "vote", (40, 60, 100), (235, 225, 190), "USA"),
    ("Schumer survives",
     "Schumer re-elected Senate majority leader after a leadership challenge.",
     "vote", (50, 70, 110), (230, 225, 200), "USA"),
    ("Canada cyberattack",
     "Government networks hit by suspected AI-enabled cyberattacks.",
     "chart", (90, 30, 50), (235, 230, 220), "AMERICAS"),
    ("Machado's plan",
     "Venezuela's Machado unveils her programme; elections promised in 2027.",
     "portrait", (120, 50, 60), (240, 220, 190), "AMERICAS"),
    ("Falklands airspace",
     "Argentina says a Falklands government aircraft violated its airspace.",
     "globe", (40, 90, 120), (225, 235, 245), "AMERICAS"),
    ("Migrant boat sinks",
     "Boat wreck off Mauritania kills at least 100 Senegalese migrants.",
     "sea", (25, 60, 90), (230, 235, 240), "AFRICA"),
    ("South Africa grows",
     "Economy returns to growth in Q3 after shrinking in Q2.",
     "chart", (40, 100, 60), (235, 240, 225), "AFRICA"),
    ("Kenya sacks coach",
     "Kenya fires coach Benni McCarthy months before co-hosting AFCON.",
     "sport", (30, 110, 60), (255, 255, 255), "AFRICA"),
    ("Tonga's drought aid",
     "Tonga draws on a $10m ADB grant as drought pressures water supplies.",
     "sun", (150, 120, 50), (250, 235, 200), "OCEANIA"),
    ("Markets mixed",
     "S&P flat, Nasdaq -0.45%, Dow +0.63%; dollar at a 19-month high.",
     "chart", (30, 60, 50), (230, 240, 230), "MARKETS"),
    ("Michael Caine dies",
     "Acclaimed British actor, two-time Oscar winner, dies at 93.",
     "film", (35, 35, 45), (230, 210, 140), "CULTURE"),
    ("Jerusalem bread",
     "Jerusalem bread wins UNESCO recognition as heritage of Palestine.",
     "bread", (130, 90, 50), (250, 235, 205), "CULTURE"),
]

WOOD = (74, 46, 27)
WOOD_LT = (96, 62, 36)
WALL = (239, 228, 206)
BRASS = (201, 162, 39)
PLACARD = (238, 222, 178)
INK = (32, 24, 16)


def draw_frame(d, x, y, w, h, story, hero=False):
    title, caption, scene, bg, fg, region = story
    d.rectangle([x, y, x + w - 1, y + h - 1], fill=WOOD)
    d.rectangle([x + 2, y + 2, x + w - 3, y + h - 3], fill=WOOD_LT)
    d.rectangle([x + 4, y + 4, x + w - 5, y + h - 5], fill=(250, 246, 236))
    pic_h = 72 if hero else 40
    px0, py0, px1 = x + 6, y + 6, x + w - 7
    py1 = py0 + pic_h - 1
    fn = SCENES[scene]
    if scene == "chart":
        fn(d, px0, py0, px1, py1, bg, fg, up=("Buffett" not in title and "Nvidia" not in title and "Canada" not in title))
    else:
        fn(d, px0, py0, px1, py1, bg, fg)
    d.rectangle([px0, py0, px1, py1], outline=(60, 40, 20), width=1)
    # region tag chip, top-left of the painting
    tag_f = font(SANS_B, 8)
    tag = " " + region + " "
    tw = d.textlength(tag, font=tag_f)
    d.rectangle([px0 + 3, py0 + 3, px0 + 3 + tw, py0 + 13], fill=(20, 16, 10))
    d.text((px0 + 3, py0 + 3), tag, font=tag_f, fill=(240, 210, 110))
    # brass placard
    qx0, qy0 = x + 6, py1 + 4
    qx1, qy1 = x + w - 7, y + h - 7
    d.rectangle([qx0, qy0, qx1, qy1], fill=PLACARD, outline=BRASS, width=1)
    inner_w = qx1 - qx0 - 8
    t_size = 15 if hero else 11
    c_size = 11 if hero else 9
    t_max = 2
    c_max = 3 if hero else 2
    t_fnt, t_lines = fit_lines(d, title, SANS_B, t_size, inner_w, t_max)
    ty = qy0 + 3
    for ln in t_lines:
        d.text((qx0 + 4, ty), ln, font=t_fnt, fill=INK)
        ty += t_fnt.size + 1
    c_fnt, c_lines = fit_lines(d, caption, SANS, c_size, inner_w, c_max)
    for ln in c_lines:
        d.text((qx0 + 4, ty), ln, font=c_fnt, fill=(70, 55, 35))
        ty += c_fnt.size + 1


def build():
    img = Image.new("RGB", (W, H), WALL)
    d = ImageDraw.Draw(img)
    # faint wall panels
    for px in range(0, W, 128):
        d.line([px, 118, px, H - 40], fill=(228, 214, 188), width=1)
    d.line([0, 118, W, 118], fill=(214, 198, 168), width=2)
    # ---- header plaque ----
    hx0, hy0, hx1, hy1 = 62, 14, 962, 108
    d.rectangle([hx0, hy0, hx1, hy1], fill=WOOD)
    d.rectangle([hx0 + 3, hy0 + 3, hx1 - 3, hy1 - 3], fill=(92, 58, 34))
    d.rectangle([hx0 + 6, hy0 + 6, hx1 - 6, hy1 - 6], outline=BRASS, width=2)
    f_title = font(SERIF_B, 42)
    t = "ONE DAY ON EARTH"
    tw = d.textlength(t, font=f_title)
    d.text(((W - tw) / 2, hy0 + 10), t, font=f_title, fill=(232, 200, 106))
    f_date = font(SANS_B, 23)
    dt = "THURSDAY 3 DECEMBER 2026"
    dw = d.textlength(dt, font=f_date)
    d.text(((W - dw) / 2, hy0 + 58), dt, font=f_date, fill=(250, 244, 224))
    # ---- gallery rows ----
    # row 0: Kim | Buffett (hero) | Spain ; rows 1-7: 5 frames each
    rest = STORIES[3:]
    rows = [[STORIES[1], STORIES[0], STORIES[2]]]
    for i in range(7):
        rows.append(rest[i * 5:(i + 1) * 5])
    row_heights = [140, 96, 96, 96, 96, 96, 96, 96]
    y = 120
    for ri, row in enumerate(rows):
        rh = row_heights[ri]
        if ri == 0:
            widths = [300, 364, 300]
            gap = 10
        else:
            widths = [190] * 5
            gap = 8
        total_w = sum(widths) + gap * (len(widths) - 1)
        x = (W - total_w) // 2
        for story, fw in zip(row, widths):
            draw_frame(d, x, y, fw, rh, story, hero=(ri == 0 and story is STORIES[0]))
            x += fw + gap
        y += rh + 6
    # ---- footer ----
    f_foot = font(SANS, 12)
    ft = "38 exhibits  \u2022  6 continents  \u2022  Every story happened or was first reported on 3 December 2026"
    fw = d.textlength(ft, font=f_foot)
    d.text(((W - fw) / 2, H - 28), ft, font=f_foot, fill=(90, 72, 48))
    return img


def main():
    out = os.environ.get("ENTRY_OUT", "entry.png")
    img = build()
    img.save(out, "PNG", optimize=True)
    print("wrote", out, img.size)


if __name__ == "__main__":
    main()
