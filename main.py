"""Front-page newspaper image: Thursday 3 December 2026 world news.

Stdlib-only Python. Renders one 1024x1024 PNG summarising the day's real
world news as a front page: masthead, lead story, two features, twelve
story cards, a markets strip and a briefs column -- 59 sourced stories in
total. Draws the PNG with pure-Python zlib/struct (no PIL). Deterministic:
fixed story data, no timestamps, no randomness, no network access.

Usage: python3 main.py
Output: $MAKEFUN_OUTPUT_DIR/entry.png (default /output/entry.png)
"""

import os
import struct
import zlib

W, H = 1024, 1024

PAPER = (247, 243, 234)
INK = (18, 18, 18)
RED = (139, 26, 26)
GREY = (110, 105, 95)
BLUE = (28, 58, 96)
LIGHT = (232, 226, 214)

# ---------------------------------------------------------------- font ----
# 5x7 pixel font. Each glyph is 7 rows; bit 4 is the leftmost pixel.
FONT = {
    'A': (0x0E, 0x11, 0x11, 0x1F, 0x11, 0x11, 0x11),
    'B': (0x1E, 0x11, 0x11, 0x1E, 0x11, 0x11, 0x1E),
    'C': (0x0E, 0x11, 0x10, 0x10, 0x10, 0x11, 0x0E),
    'D': (0x1E, 0x11, 0x11, 0x11, 0x11, 0x11, 0x1E),
    'E': (0x1F, 0x10, 0x10, 0x1E, 0x10, 0x10, 0x1F),
    'F': (0x1F, 0x10, 0x10, 0x1E, 0x10, 0x10, 0x10),
    'G': (0x0E, 0x11, 0x10, 0x17, 0x11, 0x11, 0x0F),
    'H': (0x11, 0x11, 0x11, 0x1F, 0x11, 0x11, 0x11),
    'I': (0x0E, 0x04, 0x04, 0x04, 0x04, 0x04, 0x0E),
    'J': (0x07, 0x02, 0x02, 0x02, 0x02, 0x12, 0x0C),
    'K': (0x11, 0x12, 0x14, 0x18, 0x14, 0x12, 0x11),
    'L': (0x10, 0x10, 0x10, 0x10, 0x10, 0x10, 0x1F),
    'M': (0x11, 0x1B, 0x15, 0x15, 0x11, 0x11, 0x11),
    'N': (0x11, 0x19, 0x15, 0x13, 0x11, 0x11, 0x11),
    'O': (0x0E, 0x11, 0x11, 0x11, 0x11, 0x11, 0x0E),
    'P': (0x1E, 0x11, 0x11, 0x1E, 0x10, 0x10, 0x10),
    'Q': (0x0E, 0x11, 0x11, 0x11, 0x15, 0x12, 0x0D),
    'R': (0x1E, 0x11, 0x11, 0x1E, 0x14, 0x12, 0x11),
    'S': (0x0F, 0x10, 0x10, 0x0E, 0x01, 0x01, 0x1E),
    'T': (0x1F, 0x04, 0x04, 0x04, 0x04, 0x04, 0x04),
    'U': (0x11, 0x11, 0x11, 0x11, 0x11, 0x11, 0x0E),
    'V': (0x11, 0x11, 0x11, 0x11, 0x11, 0x0A, 0x04),
    'W': (0x11, 0x11, 0x11, 0x15, 0x15, 0x1B, 0x11),
    'X': (0x11, 0x11, 0x0A, 0x04, 0x0A, 0x11, 0x11),
    'Y': (0x11, 0x11, 0x0A, 0x04, 0x04, 0x04, 0x04),
    'Z': (0x1F, 0x01, 0x02, 0x04, 0x08, 0x10, 0x1F),
    '0': (0x0E, 0x11, 0x13, 0x15, 0x19, 0x11, 0x0E),
    '1': (0x04, 0x0C, 0x04, 0x04, 0x04, 0x04, 0x0E),
    '2': (0x0E, 0x11, 0x01, 0x06, 0x08, 0x10, 0x1F),
    '3': (0x1F, 0x02, 0x04, 0x02, 0x01, 0x11, 0x0E),
    '4': (0x02, 0x06, 0x0A, 0x12, 0x1F, 0x02, 0x02),
    '5': (0x1F, 0x10, 0x1E, 0x01, 0x01, 0x11, 0x0E),
    '6': (0x06, 0x08, 0x10, 0x1E, 0x11, 0x11, 0x0E),
    '7': (0x1F, 0x01, 0x02, 0x04, 0x08, 0x08, 0x08),
    '8': (0x0E, 0x11, 0x11, 0x0E, 0x11, 0x11, 0x0E),
    '9': (0x0E, 0x11, 0x11, 0x0F, 0x01, 0x02, 0x0C),
    ' ': (0, 0, 0, 0, 0, 0, 0),
    '.': (0, 0, 0, 0, 0, 0x0C, 0x0C),
    ',': (0, 0, 0, 0, 0x0C, 0x04, 0x08),
    ':': (0, 0x0C, 0x0C, 0, 0x0C, 0x0C, 0),
    ';': (0, 0x0C, 0x0C, 0, 0x0C, 0x04, 0x08),
    '!': (0x04, 0x04, 0x04, 0x04, 0x04, 0, 0x04),
    '?': (0x0E, 0x11, 0x01, 0x02, 0x04, 0, 0x04),
    '-': (0, 0, 0, 0x1F, 0, 0, 0),
    '(': (0x02, 0x04, 0x08, 0x08, 0x08, 0x04, 0x02),
    ')': (0x08, 0x04, 0x02, 0x02, 0x02, 0x04, 0x08),
    '/': (0x01, 0x01, 0x02, 0x04, 0x08, 0x10, 0x10),
    '%': (0x19, 0x19, 0x02, 0x04, 0x08, 0x13, 0x13),
    '$': (0x04, 0x0F, 0x14, 0x0E, 0x05, 0x1E, 0x04),
    '&': (0x0C, 0x12, 0x14, 0x08, 0x15, 0x12, 0x0D),
    '+': (0, 0x04, 0x04, 0x1F, 0x04, 0x04, 0),
    '=': (0, 0, 0x1F, 0, 0x1F, 0, 0),
    '*': (0, 0x04, 0x15, 0x0E, 0x15, 0x04, 0),
    '#': (0x0A, 0x0A, 0x1F, 0x0A, 0x1F, 0x0A, 0x0A),
    '"': (0x0A, 0x0A, 0x0A, 0, 0, 0, 0),
    "'": (0x04, 0x04, 0x08, 0, 0, 0, 0),
    '>': (0x08, 0x04, 0x02, 0x01, 0x02, 0x04, 0x08),
    '<': (0x02, 0x04, 0x08, 0x10, 0x08, 0x04, 0x02),
    '|': (0x04, 0x04, 0x04, 0x04, 0x04, 0x04, 0x04),
    '_': (0, 0, 0, 0, 0, 0, 0x1F),
}
BLANK = (0, 0, 0, 0, 0, 0, 0)


def glyph(ch):
    return FONT.get(ch, FONT.get(ch.upper(), BLANK))


def text_width(text, scale):
    return len(text) * 6 * scale


def wrap_text(text, max_width, scale):
    """Greedy word wrap; returns list of lines fitting max_width pixels."""
    max_chars = max(1, max_width // (6 * scale))
    lines = []
    for para in text.split("\n"):
        words = para.split()
        if not words:
            lines.append("")
            continue
        cur = words[0]
        for w in words[1:]:
            if len(cur) + 1 + len(w) <= max_chars:
                cur += " " + w
            else:
                lines.append(cur)
                cur = w
        lines.append(cur)
    return lines


# -------------------------------------------------------------- canvas ----
class Canvas:
    def __init__(self, w, h, bg):
        self.w, self.h = w, h
        self.px = bytearray(bg * (w * h))

    def set(self, x, y, color):
        if 0 <= x < self.w and 0 <= y < self.h:
            i = (y * self.w + x) * 3
            self.px[i], self.px[i + 1], self.px[i + 2] = color

    def rect(self, x, y, w, h, color):
        for yy in range(y, y + h):
            base = (yy * self.w + x) * 3
            for xx in range(w):
                i = base + xx * 3
                self.px[i], self.px[i + 1], self.px[i + 2] = color

    def hline(self, x, y, w, color, thick=1):
        self.rect(x, y, w, thick, color)

    def vline(self, x, y, h, color, thick=1):
        self.rect(x, y, thick, h, color)

    def box(self, x, y, w, h, color, thick=1):
        self.hline(x, y, w, color, thick)
        self.hline(x, y + h - thick, w, color, thick)
        self.vline(x, y, h, color, thick)
        self.vline(x + w - thick, y, h, color, thick)

    def draw_text(self, x, y, text, scale, color):
        cx = x
        for ch in text:
            g = glyph(ch)
            for row in range(7):
                bits = g[row]
                if not bits:
                    continue
                for col in range(5):
                    if bits & (1 << (4 - col)):
                        px0 = cx + col * scale
                        py0 = y + row * scale
                        for dy in range(scale):
                            for dx in range(scale):
                                self.set(px0 + dx, py0 + dy, color)
            cx += 6 * scale
        return cx

    def draw_lines(self, x, y, lines, scale, color, leading=2):
        for ln in lines:
            self.draw_text(x, y, ln, scale, color)
            y += 7 * scale + leading
        return y

    def circle(self, cx, cy, r, color):
        for yy in range(cy - r, cy + r + 1):
            for xx in range(cx - r, cx + r + 1):
                if (xx - cx) ** 2 + (yy - cy) ** 2 <= r * r:
                    self.set(xx, yy, color)


def png_bytes(canvas):
    """Encode the canvas as a 24-bit RGB PNG (filter 0, zlib level 9)."""
    w, h = canvas.w, canvas.h
    raw = bytearray()
    stride = w * 3
    for y in range(h):
        raw.append(0)
        raw += canvas.px[y * stride:(y + 1) * stride]
    comp = zlib.compress(bytes(raw), 9)

    def chunk(tag, data):
        out = struct.pack(">I", len(data)) + tag + data
        out += struct.pack(">I", zlib.crc32(tag + data) & 0xFFFFFFFF)
        return out

    ihdr = struct.pack(">IIBBBBB", w, h, 8, 2, 0, 0, 0)
    return (b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", ihdr)
            + chunk(b"IDAT", comp) + chunk(b"IEND", b""))

# ------------------------------------------------------------- stories ----
# Every story below is real, published on Thursday 3 December 2026 (or the
# night of 2-3 Dec), as reported by Reuters, BBC, AP, Al Jazeera, The
# Guardian, NDTV, WSJ, Yonhap, AFP and other wires that day.

LEAD = {
    "kicker": "WAR IN UKRAINE",
    "headline": "RUSSIAN STRIKES KILL AT LEAST 24 IN UKRAINE; GERMAN EMBASSY IN KYIV HIT",
    "deck": ("Moscow's deadliest barrage in weeks hits Kyiv and Kharkiv - a bus "
             "station strike kills six - as NATO ministers warn the war could "
             "spill beyond Ukraine's borders."),
    "body": ("At least 24 people were killed and more than 90 wounded as Russia "
             "launched large-scale air strikes across Ukraine from Dec 2 into "
             "Dec 3, Ukrainian officials said. Six died at a Kharkiv bus "
             "station and eight in Kyiv, where a missile hit the capital's "
             "embassy district and damaged the German embassy - the third "
             "diplomatic mission struck in under two weeks. President "
             "Volodymyr Zelenskyy said Ukraine is ready to halt fighting "
             "along the current front line and turn to diplomacy, calling it "
             "a very big step, as US Secretary of State Marco Rubio warned "
             "allies in Brussels of 'unimaginable' dangers if the war spreads."),
}

FEATURES = [
    {
        "tag": "OBITUARY",
        "headline": "WARREN BUFFETT DIES AT 96",
        "body": ("Berkshire Hathaway announced its legendary chairman and CEO "
                 "died on Tuesday at 96, closing a six-decade investing "
                 "career that made him the world's most watched investor. "
                 "Tributes poured in from Wall Street and world leaders."),
    },
    {
        "tag": "ASIA",
        "headline": "KIM ENDS FIRST STATE VISIT TO CHINA AFTER TALKS WITH XI",
        "body": ("North Korea's Kim Jong Un left Beijing by special train after "
                 "his first state visit to China, where Xi Jinping pledged "
                 "'steadfast support'. Kim toured Tianjin, visiting the "
                 "urban planning hall and Guwenhua Street, then headed home."),
    },
]

# Twelve cards: tag, headline (fits 2 lines at scale 2), one-line deck.
CARDS = [
    ("WASHINGTON", "TRUMP CLEARS SYRIA FOR US MILITARY AID",
     "Normalising ties; arms sales still need Congress."),
    ("TECH", "HUANG GRILLED OVER CHIPS REACHING CHINA",
     "Senators say Nvidia's lawyer contradicted Huang."),
    ("MIGRATION", "224 DEAD AS MIGRANT BOAT CAPSIZES OFF MAURITANIA",
     "Hundreds feared dead in a catastrophic capsizing."),
    ("WASHINGTON", "SENATE PASSES EPSTEIN FILES BILL",
     "Unanimous vote compels release of more documents."),
    ("COURTS", "SUPREME COURT WEIGHS BANS ON AR-15-STYLE RIFLES",
     "Challenge heard; ruling expected by late June."),
    ("DEFENCE", "TRUMP SEEKS $1.5 TRILLION DEFENCE BUDGET",
     "Would nearly double the Space Force budget."),
    ("SUDAN", "UAE QUITS SUDAN PEACE GROUP AS EFFORTS FALTER",
     "Abu Dhabi pulls out of the US-led Quartet."),
    ("WEST BANK", "ISRAEL RAZES SIX SETTLER OUTPOSTS IN RARE MOVE",
     "Army acts after settler attacks and church arson."),
    ("EUROPE", "ESTONIA SHUTS ROAD BORDERS WITH RUSSIA",
     "Tallinn cites sabotage risk as tensions rise."),
    ("DEFENCE", "GERMANY PLANS $7 BILLION SPACE DEFENCE PACKAGE",
     "Berlin to put a 6.7bn euro package to parliament."),
    ("SPACE", "PENTAGON CONFIRMS CHINA TESTED A SPACE WEAPON",
     "US says Beijing tested an orbital weapon."),
    ("SEOUL", "EX-FIRST LADY'S JAIL TERM UPHELD OVER BRIBERY",
     "Top court confirms the five-year sentence."),
]

MARKETS = ("MARKETS   Brent $95.43  |  WTI $86.99  |  Yen past 160 per dollar  |  "
           "Bitcoin near $59,000  |  Salesforce -10% on weak guidance")

# 44 one-line briefs, each under 78 characters so it fits one line.
BRIEFS = [
    "Hackers used AI agent tools to steal 740,000 credit card records",
    "WSJ: Russian experts helping Iran build intercontinental missiles",
    "Nobel Peace Prize body chief will not get a new term, days before ceremony",
    "Hezbollah supporters protest in Beirut for a second evening",
    "US judge approves Epstein estate's $35m settlement with accusers",
    "Rubio: Ukraine war spillover carries 'unimaginable' dangers",
    "Senegal asks TikTok to remove migrant boat content after deaths at sea",
    "Russia: Ukraine used Albanian coast for attacks on its ships off Libya",
    "Kim tours Tianjin's Guwenhua Street before heading home by train",
    "Taiwan local elections: KMT, TPP and DPP each claim gains",
    "Yen breaks 160 per dollar; Japan, US finance chiefs plan online talks",
    "Senators question whether Nvidia changed accounting to hide chip sales",
    "US: AI firms found potential weaknesses in current encryption",
    "El Salvador begins mass trial of 564 alleged Barrio 18 gang leaders",
    "Costa Rica opens $33.1m CECOT-style prison, mulls following El Salvador",
    "King Charles attends Advent service at Syriac Orthodox cathedral",
    "Prince Harry denied taxpayer-funded police protection in the UK",
    "Lost telegram announcing Pearl Harbor attack recovered by US archives",
    "France detains ex-Assad adviser Bassam Hassan after Lebanon extradition",
    "Cambodian man lured by factory job in Russia ended up training for combat",
    "US Army review: radar missed drone that killed 6 soldiers in Kuwait",
    "After 3 Russian missiles hit Poland, Warsaw asks NATO allies for help",
    "Houthi missile hits Riyadh office tower; four people injured",
    "Saudi-led coalition intercepts Houthi drones near Riyadh",
    "Four children killed as Houthi drone hits displaced family's tent in Yemen",
    "An-26 plane crashes in eastern Libya, in Haftar-held territory",
    "Swiss court jails ex-Belarusian officer for enforced disappearance",
    "French police search Sarkozy's office in 2022 World Cup probe",
    "Paris court upholds Sarkozy's Libya conviction; five-year sentence stands",
    "Eisenkot seals coalition deals with Bennett, nears replacing Netanyahu",
    "Bennett rejects an Eisenkot government backed by Arab-led parties",
    "Spain: Feijoo poised to become PM after election win; Sanchez resigns",
    "MLB lockout begins as owners and players fight over salary cap",
    "England beat Australia by seven runs to clinch T20 series 3-1",
    "Chess: Gukesh halts losing streak; Sindarov keeps two-point lead",
    "SpaceX targets Dec 4 for 15th booster flight; Q3 revenue up 161%",
    "El Salvador's bitcoin reserve hits 7,852 BTC, most per resident",
    "OpenAI reverses Cursor cutoff after new deal with SpaceX",
    "Anthropic delays next AI model; Amodei calls for frontier AI laws",
    "Meta explores renting Google's AI chips for its data centres",
    "Google ordered to halt AI data centre build in Belgium without permit",
    "UK PM: welfare department hack was AI-enabled",
    "Beach Boys co-founder Mike Love dies of cardiac arrest at 85",
    "Michael Caine, Oscar-winning actor, dies at 93",
    "India: delimitation bills face Rajya Sabha test; RBI decision due Dec 4",
]

SOURCES = ("Sources: Reuters, BBC, AP, Al Jazeera, The Guardian, NDTV, WSJ, Yonhap, "
           "AFP, Le Monde, Fox News, SCMP. All stories published 3 December 2026.")

# -------------------------------------------------------------- layout ----
MARGIN = 24
CONTENT_W = W - 2 * MARGIN  # 976


def fit_line(text, max_chars):
    """Truncate text to one line of at most max_chars, at a word boundary."""
    if len(text) <= max_chars:
        return text
    cut = text[:max_chars - 3].rsplit(" ", 1)[0]
    return cut + "..."


def render():
    c = Canvas(W, H, PAPER)
    story_count = 1 + len(FEATURES) + len(CARDS) + len(BRIEFS)
    x0 = MARGIN

    # ---- masthead ----
    title = "THE WORLD TODAY"
    tscale = 9
    tw = text_width(title, tscale)
    tx = (W - tw) // 2
    c.draw_text(tx, 14, title, tscale, INK)
    # small globe emblem left of the masthead: blue disc, paper meridians
    gx, gy, gr = 62, 45, 22
    c.circle(gx, gy, gr, BLUE)
    c.hline(gx - gr + 2, gy - 7, 2 * gr - 4, PAPER, 2)
    c.hline(gx - gr + 2, gy + 5, 2 * gr - 4, PAPER, 2)
    c.vline(gx, gy - gr + 2, 2 * gr - 4, PAPER, 2)
    c.hline(x0, 84, CONTENT_W, INK, 3)
    dateline = ("THURSDAY 3 DECEMBER 2026  |  %d STORIES  |  "
                "WORLD NEWS IN ONE PAGE" % story_count)
    c.draw_text((W - text_width(dateline, 2)) // 2, 92, dateline, 2, RED)
    c.hline(x0, 112, CONTENT_W, INK, 1)

    # ---- lead story ----
    y = 120
    c.draw_text(x0, y, LEAD["kicker"], 2, RED)
    y += 22
    head_lines = wrap_text(LEAD["headline"], CONTENT_W, 4)
    y = c.draw_lines(x0, y, head_lines, 4, INK, leading=6)
    y += 6
    deck_lines = wrap_text(LEAD["deck"], CONTENT_W, 2)
    y = c.draw_lines(x0, y, deck_lines, 2, INK, leading=4)
    y += 6
    body_lines = wrap_text(LEAD["body"], CONTENT_W, 1)
    y = c.draw_lines(x0, y, body_lines, 1, INK, leading=2)
    c.hline(x0, 316, CONTENT_W, INK, 2)

    # ---- two features ----
    fy = 326
    col_w = (CONTENT_W - 16) // 2
    for i, feat in enumerate(FEATURES):
        fx = x0 + i * (col_w + 16)
        c.draw_text(fx, fy, feat["tag"], 1, RED)
        hl = wrap_text(feat["headline"], col_w, 2)[:2]
        yy = c.draw_lines(fx, fy + 12, hl, 2, INK, leading=4)
        body = wrap_text(feat["body"], col_w, 1)[:3]
        c.draw_lines(fx, yy + 4, body, 1, INK, leading=2)
        if i == 0:
            c.vline(fx + col_w + 8, fy, 118, GREY, 1)
    c.hline(x0, 452, CONTENT_W, INK, 1)

    # ---- markets strip ----
    c.draw_text(x0, 460, MARKETS, 1, BLUE)
    c.hline(x0, 478, CONTENT_W, INK, 2)

    # ---- twelve cards, 3 columns x 4 rows ----
    cy = 488
    c.draw_text(x0, cy, "MORE TOP STORIES", 2, RED)
    card_w = (CONTENT_W - 2 * 12) // 3
    row_h = 64
    gy0 = cy + 22
    for idx, (tag, head, deck) in enumerate(CARDS):
        row, col = divmod(idx, 3)
        cx = x0 + col * (card_w + 12)
        cy0 = gy0 + row * row_h
        c.draw_text(cx, cy0, tag, 1, RED)
        hl = wrap_text(head, card_w, 2)[:2]
        yy = c.draw_lines(cx, cy0 + 11, hl, 2, INK, leading=4)
        deck1 = fit_line(deck, card_w // 6)
        c.draw_text(cx, yy + 3, deck1, 1, GREY)
        if col < 2:
            c.vline(cx + card_w + 6, cy0, row_h - 10, LIGHT, 1)
        if row < 3:
            c.hline(cx, cy0 + row_h - 6, card_w, LIGHT, 1)

    # ---- briefs, two columns ----
    by = gy0 + 4 * row_h + 6
    c.draw_text(x0, by, "THE DAY IN BRIEF", 2, RED)
    brief_y = by + 22
    half = (len(BRIEFS) + 1) // 2
    bcol_w = (CONTENT_W - 16) // 2
    for i, b in enumerate(BRIEFS):
        col = 0 if i < half else 1
        row = i if col == 0 else i - half
        bx = x0 + col * (bcol_w + 16)
        byy = brief_y + row * 9
        c.draw_text(bx, byy, ">", 1, RED)
        line = fit_line(b, (bcol_w - 10) // 6)
        c.draw_text(bx + 10, byy, line, 1, INK)

    # ---- footer ----
    c.hline(x0, 994, CONTENT_W, INK, 1)
    c.draw_text(x0, 1002, SOURCES, 1, GREY)
    c.draw_text(x0, 1013, "Compiled from the day's wires. One image, the whole world.",
                1, GREY)
    return c, story_count


# ------------------------------------------------------------------ main ----
def main():
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    out_path = os.path.join(out_dir, "entry.png")
    os.makedirs(out_dir, exist_ok=True)
    canvas, story_count = render()
    data = png_bytes(canvas)
    with open(out_path, "wb") as f:
        f.write(data)
    print("Wrote %s (%d bytes, %d stories, %dx%d)"
          % (out_path, len(data), story_count, W, H))


if __name__ == "__main__":
    main()
