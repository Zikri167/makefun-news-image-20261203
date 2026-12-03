#!/usr/bin/env python3
"""Render a deterministic 1024x1024 world-news front page as entry.png.

Flat vector-style poster drawn with Pillow only. No randomness, no clock:
every coordinate and string below is fixed, so repeated runs produce the
same bytes.
"""

import os

from PIL import Image, ImageDraw, ImageFont

W = H = 1024

PAPER = (247, 241, 227)
INK = (24, 24, 28)
NAVY = (18, 36, 74)
NAVY_SOFT = (38, 58, 102)
CRIMSON = (178, 24, 43)
CRIMSON_DARK = (140, 16, 34)
WHITE = (255, 255, 255)
CREAM_LINE = (214, 203, 178)
TEAL = (0, 112, 120)
TEAL_SOFT = (196, 226, 224)
GOLD = (176, 124, 22)
GOLD_SOFT = (243, 229, 190)
SKY = (214, 228, 244)
UKR_BLUE = (0, 87, 184)
UKR_YELLOW = (255, 215, 0)
FLAME = (244, 141, 32)
PANEL_BG = (255, 252, 244)

FONT_CANDIDATES_BOLD = [
    "/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf",
    "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
    "/usr/share/fonts/truetype/noto/NotoSans-Bold.ttf",
]
FONT_CANDIDATES_REG = [
    "/usr/share/fonts/truetype/liberation/LiberationSans-Regular.ttf",
    "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",
    "/usr/share/fonts/truetype/noto/NotoSans-Regular.ttf",
]
FONT_CANDIDATES_SERIF_BOLD = [
    "/usr/share/fonts/truetype/liberation/LiberationSerif-Bold.ttf",
    "/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf",
]


def pick_font(candidates, size):
    for path in candidates:
        if os.path.exists(path):
            return ImageFont.truetype(path, size)
    return ImageFont.load_default()


def text_w(draw, s, font):
    return draw.textlength(s, font=font)


def draw_centered(draw, cx, y, s, font, fill):
    w = text_w(draw, s, font)
    draw.text((cx - w / 2, y), s, font=font, fill=fill)
    return w


def fit_font(draw, s, candidates, max_w, start_size, min_size=20):
    size = start_size
    while size > min_size:
        f = pick_font(candidates, size)
        if text_w(draw, s, f) <= max_w:
            return f, size
        size -= 2
    return pick_font(candidates, min_size), min_size


def wrap_lines(draw, text, font, max_w):
    words = text.split()
    lines, cur = [], ""
    for word in words:
        trial = word if not cur else cur + " " + word
        if text_w(draw, trial, font) <= max_w or not cur:
            cur = trial
        else:
            lines.append(cur)
            cur = word
    if cur:
        lines.append(cur)
    return lines


def draw_globe(draw, cx, cy, r, color):
    draw.ellipse([cx - r, cy - r, cx + r, cy + r], outline=color, width=4)
    for frac in (0.45, 0.8):
        rx = r * frac
        draw.ellipse([cx - rx, cy - r, cx + rx, cy + r], outline=color, width=2)
    draw.line([cx - r, cy, cx + r, cy], fill=color, width=2)
    for dy in (-0.55, 0.55):
        y = cy + dy * r
        half = (r * r - (dy * r) ** 2) ** 0.5
        draw.line([cx - half, y, cx + half, y], fill=color, width=2)


def draw_tag(draw, x, y, label, font, bg):
    pad_x, pad_y = 10, 5
    w = text_w(draw, label, font)
    h = font.size + pad_y * 2
    draw.rounded_rectangle([x, y, x + w + pad_x * 2, y + h], radius=6, fill=bg)
    draw.text((x + pad_x, y + pad_y - 1), label, font=font, fill=WHITE)
    return h


def panel_frame(draw, box, accent):
    x0, y0, x1, y1 = box
    draw.rectangle(box, fill=PANEL_BG, outline=NAVY, width=3)
    draw.rectangle([x0, y0, x1, y0 + 8], fill=accent)


def draw_train_scene(draw, box):
    """Compact scene: Beijing gate at left, armored train at right, flags above."""
    x0, y0, x1, y1 = box
    draw.rectangle(box, fill=SKY)
    ground = y1 - 14
    # gate silhouette with a two-tier roof, kept clear of the train
    gx0, gx1 = x0 + 14, x0 + 104
    draw.rectangle([gx0, ground - 30, gx1, ground], fill=CRIMSON_DARK)
    draw.polygon([(gx0 - 6, ground - 30), (gx1 + 6, ground - 30),
                  (gx1 - 12, ground - 44), (gx0 + 12, ground - 44)], fill=NAVY)
    draw.polygon([(gx0 + 18, ground - 44), (gx1 - 18, ground - 44),
                  (gx1 - 28, ground - 56), (gx0 + 28, ground - 56)], fill=NAVY)
    for wx in range(gx0 + 10, gx1 - 8, 22):
        draw.rectangle([wx, ground - 22, wx + 10, ground - 10], fill=GOLD_SOFT)
    # arched gateway opening so the block reads as a city gate
    acx = (gx0 + gx1) // 2
    draw.pieslice([acx - 11, ground - 26, acx + 11, ground - 4], start=180, end=360, fill=PAPER)
    draw.rectangle([acx - 11, ground - 15, acx + 11, ground], fill=PAPER)
    # two flags on short poles above the train
    for fx, kind in [(x0 + 168, "cn"), (x0 + 224, "kp")]:
        draw.line([fx, y0 + 6, fx, ground - 34], fill=NAVY, width=3)
        if kind == "cn":
            draw.rectangle([fx, y0 + 6, fx + 36, y0 + 26], fill=CRIMSON)
            draw.ellipse([fx + 4, y0 + 9, fx + 13, y0 + 18], fill=(255, 222, 0))
        else:
            draw.rectangle([fx, y0 + 6, fx + 36, y0 + 26], fill=WHITE, outline=NAVY, width=1)
            draw.rectangle([fx, y0 + 11, fx + 36, y0 + 21], fill=CRIMSON)
            draw.rectangle([fx, y0 + 8, fx + 36, y0 + 10], fill=UKR_BLUE)
            draw.rectangle([fx, y0 + 22, fx + 36, y0 + 24], fill=UKR_BLUE)
            draw.ellipse([fx + 5, y0 + 13, fx + 13, y0 + 19], fill=WHITE)
    # train body
    tx0, tx1 = x0 + 124, x1 - 12
    ty0, ty1 = ground - 34, ground - 6
    draw.rounded_rectangle([tx0, ty0, tx1, ty1], radius=8, fill=NAVY)
    for wx in range(tx0 + 12, tx1 - 30, 30):
        draw.rectangle([wx, ty0 + 7, wx + 18, ty0 + 19], fill=(255, 236, 170))
    draw.rectangle([tx0, ty1 - 6, tx1, ty1 - 3], fill=CRIMSON)
    for wx in (tx0 + 30, tx1 - 44):
        draw.ellipse([wx - 8, ty1 - 3, wx + 8, ty1 + 9], fill=INK)
    draw.line([x0 + 8, ground + 8, x1 - 6, ground + 8], fill=NAVY, width=3)
    for sx in range(x0 + 16, x1 - 16, 26):
        draw.line([sx, ground + 4, sx + 12, ground + 12], fill=NAVY_SOFT, width=2)


def draw_kyiv_scene(draw, box):
    """Night skyline with three descending missile trails and a blue-yellow base."""
    x0, y0, x1, y1 = box
    draw.rectangle(box, fill=(24, 34, 66))
    ground = y1 - 10
    # trails first, ending in the sky band above the rooftops
    for sx, ex, ey in [(x0 + 30, x0 + 190, y0 + 30),
                       (x0 + 170, x0 + 320, y0 + 22),
                       (x0 + 290, x1 - 40, y0 + 34)]:
        pts = []
        for t in range(21):
            u = t / 20
            px = sx + (ex - sx) * u
            py = (y0 + 5) + (ey - y0 - 5) * (u ** 1.7)
            pts.append((px, py))
        draw.line(pts, fill=FLAME, width=4)
        hx, hy = pts[-1]
        draw.ellipse([hx - 6, hy - 6, hx + 6, hy + 6], fill=(255, 240, 180))
    heights = [22, 34, 20, 38, 26, 32, 22, 36]
    bw = (x1 - x0 - 24) / len(heights)
    for i, h in enumerate(heights):
        bx = x0 + 12 + i * bw
        draw.rectangle([bx, ground - h, bx + bw - 6, ground], fill=(10, 14, 30))
        for wy in range(int(ground - h + 6), int(ground - 6), 12):
            draw.rectangle([bx + 6, wy, bx + 11, wy + 5], fill=(255, 224, 130))
    draw.rectangle([x0, y1 - 8, x1, y1 - 4], fill=UKR_BLUE)
    draw.rectangle([x0, y1 - 4, x1, y1], fill=UKR_YELLOW)


def draw_un_scene(draw, box):
    """UN-style globe with laurel at left, balance scales at right."""
    x0, y0, x1, y1 = box
    draw.rectangle(box, fill=TEAL_SOFT)
    cx, cy = x0 + 64, (y0 + y1) // 2
    r = (y1 - y0) // 2 - 5
    draw_globe(draw, cx, cy, r, TEAL)
    draw.arc([cx - r - 10, cy - r - 2, cx + r + 10, cy + r + 8], start=200, end=340, fill=TEAL, width=4)
    # scales sized to the strip
    sx = x1 - 86
    top = y0 + 8
    draw.line([sx, top, sx, y1 - 12], fill=NAVY, width=4)
    draw.line([sx - 46, top + 6, sx + 46, top + 6], fill=NAVY, width=4)
    draw.ellipse([sx - 5, top - 2, sx + 5, top + 7], fill=GOLD)
    for px in (sx - 46, sx + 46):
        draw.line([px, top + 6, px - 16, top + 28], fill=NAVY, width=3)
        draw.line([px, top + 6, px + 16, top + 28], fill=NAVY, width=3)
        draw.chord([px - 19, top + 22, px + 19, top + 40], start=0, end=180, fill=GOLD)
    draw.rectangle([sx - 22, y1 - 12, sx + 22, y1 - 6], fill=NAVY)


def draw_buffett_scene(draw, box):
    """Thin tribute strip: rising chart, spectacles, and a candle, side by side."""
    x0, y0, x1, y1 = box
    draw.rectangle(box, fill=GOLD_SOFT)
    mid_y = (y0 + y1) // 2
    # rising chart on the left third
    pts = [(x0 + 14, y1 - 10), (x0 + 58, y1 - 18), (x0 + 94, y1 - 14),
           (x0 + 132, y1 - 28), (x0 + 168, y0 + 10)]
    draw.line(pts, fill=(20, 120, 60), width=4)
    ax, ay = pts[-1]
    draw.polygon([(ax + 2, ay - 2), (ax - 12, ay), (ax - 2, ay + 10)], fill=(20, 120, 60))
    # spectacles in the middle
    gx, gy = x0 + 216, mid_y - 11
    draw.rounded_rectangle([gx, gy, gx + 34, gy + 22], radius=7, outline=NAVY, width=4)
    draw.rounded_rectangle([gx + 42, gy, gx + 76, gy + 22], radius=7, outline=NAVY, width=4)
    draw.line([gx + 34, gy + 7, gx + 42, gy + 7], fill=NAVY, width=4)
    # candle on the right
    cx = x1 - 44
    draw.rectangle([cx - 9, y1 - 24, cx + 9, y1 - 8], fill=WHITE, outline=NAVY, width=2)
    draw.ellipse([cx - 6, y1 - 38, cx + 6, y1 - 24], fill=FLAME)
    draw.ellipse([cx - 2, y1 - 33, cx + 2, y1 - 25], fill=(255, 230, 150))
    draw.rectangle([cx - 16, y1 - 8, cx + 16, y1 - 4], fill=GOLD)


def main():
    img = Image.new("RGB", (W, H), PAPER)
    d = ImageDraw.Draw(img)

    f_mast = pick_font(FONT_CANDIDATES_SERIF_BOLD, 58)
    f_strip = pick_font(FONT_CANDIDATES_REG, 20)
    f_date, _ = fit_font(d, "THURSDAY, 3 DECEMBER 2026", FONT_CANDIDATES_BOLD, 920, 50)
    f_lead_head, _ = fit_font(d, "KIM ARRIVES IN BEIJING", FONT_CANDIDATES_BOLD, 900, 56, min_size=44)
    f_head = pick_font(FONT_CANDIDATES_BOLD, 48)
    f_sub = pick_font(FONT_CANDIDATES_REG, 24)
    f_sub_b = pick_font(FONT_CANDIDATES_BOLD, 24)
    f_tag = pick_font(FONT_CANDIDATES_BOLD, 20)
    f_item = pick_font(FONT_CANDIDATES_REG, 20)
    f_item_b = pick_font(FONT_CANDIDATES_BOLD, 20)

    # outer frame
    d.rectangle([10, 10, W - 11, H - 11], outline=NAVY, width=5)
    d.rectangle([20, 20, W - 21, H - 21], outline=NAVY, width=2)

    # masthead
    draw_globe(d, 100, 66, 40, NAVY)
    draw_globe(d, W - 100, 66, 40, NAVY)
    draw_centered(d, W // 2, 24, "THE WORLD TODAY", f_mast, NAVY)
    d.line([60, 96, W - 60, 96], fill=NAVY, width=3)
    draw_centered(d, W // 2, 102, "World news of one day · Thursday 3 December 2026", f_strip, NAVY_SOFT)

    # date banner
    d.rectangle([36, 130, W - 36, 184], fill=CRIMSON)
    d.rectangle([36, 130, W - 36, 136], fill=CRIMSON_DARK)
    draw_centered(d, W // 2, 136, "THURSDAY, 3 DECEMBER 2026", f_date, WHITE)

    # ---- lead panel: headline owns its line, text left, scene right ----
    lead = (36, 196, W - 36, 404)
    panel_frame(d, lead, CRIMSON)
    draw_tag(d, 56, 210, "ASIA · DIPLOMACY", f_tag, CRIMSON)
    draw_tag(d, W - 56 - text_w(d, "3 DEC", f_tag) - 20, 210, "3 DEC", f_tag, NAVY)
    d.text((56, 248), "KIM ARRIVES IN BEIJING", font=f_lead_head, fill=NAVY)
    lead_sub = ("Kim Jong Un reaches Beijing by armored train for his first "
                "state visit to China, meeting Xi Jinping; both sides "
                "pledge closer ties.")
    y = 314
    for line in wrap_lines(d, lead_sub, f_sub, 540)[:3]:
        d.text((56, y), line, font=f_sub, fill=INK)
        y += 28
    draw_train_scene(d, (630, 314, W - 56, 398))

    # ---- middle panels ----
    mid_y0, mid_y1 = 416, 700
    left = (36, mid_y0, 500, mid_y1)
    right = (524, mid_y0, W - 36, mid_y1)
    panel_frame(d, left, UKR_BLUE)
    draw_tag(d, 52, mid_y0 + 12, "EUROPE · WAR", f_tag, UKR_BLUE)
    draw_tag(d, 500 - 16 - text_w(d, "3 DEC", f_tag) - 20, mid_y0 + 12, "3 DEC", f_tag, NAVY)
    d.text((52, mid_y0 + 50), "KYIV UNDER FIRE", font=f_head, fill=NAVY)
    kyiv_sub = ("Ukraine strikes kill 24; Germany's Kyiv embassy damaged. "
                "Putin talks five hours with Trump's envoy.")
    y = mid_y0 + 110
    for line in wrap_lines(d, kyiv_sub, f_sub, 428)[:3]:
        d.text((52, y), line, font=f_sub, fill=INK)
        y += 28
    draw_kyiv_scene(d, (52, mid_y1 - 84, 484, mid_y1 - 12))

    panel_frame(d, right, TEAL)
    draw_tag(d, 540, mid_y0 + 12, "MIDDLE EAST · RIGHTS", f_tag, TEAL)
    draw_tag(d, W - 52 - text_w(d, "3 DEC", f_tag) - 20, mid_y0 + 12, "3 DEC", f_tag, NAVY)
    d.text((540, mid_y0 + 50), "WAR-CRIMES", font=f_head, fill=NAVY)
    d.text((540, mid_y0 + 98), "WARNING", font=f_head, fill=NAVY)
    un_sub = ("UN: Israel, Hezbollah may have committed war crimes in "
              "Lebanon. Pope Leo XIV condemns church fires.")
    y = mid_y0 + 154
    for line in wrap_lines(d, un_sub, f_sub, 428)[:3]:
        d.text((540, y), line, font=f_sub, fill=INK)
        y += 26
    draw_un_scene(d, (540, mid_y1 - 50, W - 52, mid_y1 - 12))

    # ---- bottom panels ----
    bot_y0, bot_y1 = 712, 994
    bleft = (36, bot_y0, 500, bot_y1)
    bright = (524, bot_y0, W - 36, bot_y1)
    panel_frame(d, bleft, GOLD)
    draw_tag(d, 52, bot_y0 + 10, "MARKETS · OBITUARY", f_tag, GOLD)
    draw_tag(d, 500 - 16 - text_w(d, "3 DEC", f_tag) - 20, bot_y0 + 10, "3 DEC", f_tag, NAVY)
    d.text((52, bot_y0 + 44), "FAREWELL TO", font=f_head, fill=NAVY)
    d.text((52, bot_y0 + 92), "THE ORACLE", font=f_head, fill=NAVY)
    buf_sub = ("Tributes pour in today for Warren Buffett, dead at 96, "
               "'Oracle of Omaha', Berkshire Hathaway chairman emeritus.")
    y = bot_y0 + 148
    for line in wrap_lines(d, buf_sub, f_sub, 428)[:3]:
        d.text((52, y), line, font=f_sub, fill=INK)
        y += 27
    draw_buffett_scene(d, (52, bot_y1 - 52, 484, bot_y1 - 12))

    panel_frame(d, bright, NAVY)
    draw_tag(d, 540, bot_y0 + 10, "AROUND THE WORLD", f_tag, NAVY)
    draw_tag(d, W - 52 - text_w(d, "3 DEC", f_tag) - 20, bot_y0 + 10, "3 DEC", f_tag, CRIMSON)
    items = [
        ("MAURITANIA", "100+ feared dead at sea"),
        ("CALIFORNIA", "deadly flash-flood warnings"),
        ("ALASKA", "7.5 quake; tsunami warning"),
        ("WASHINGTON", "Epstein-files bill passes"),
        ("ESTONIA", "closes border with Russia"),
        ("CONGO", "Ebola 6,000+ dead; trial starts"),
        ("INDIA", "women's 33% quota approved"),
        ("PENTAGON", "China anti-satellite test"),
        ("OXFORD", "Word of Year: 'slopaganda'"),
        ("GAZA", "two MSF staff killed"),
    ]
    y = bot_y0 + 48
    for place, rest in items:
        d.ellipse([542, y + 7, 550, y + 15], fill=CRIMSON)
        d.text((558, y), place, font=f_item_b, fill=NAVY)
        pw = text_w(d, place + " ", f_item_b)
        d.text((558 + pw, y), "· " + rest, font=f_item, fill=INK)
        y += 23
        d.line([542, y - 3, W - 54, y - 3], fill=CREAM_LINE, width=1)

    out = os.path.join(os.path.dirname(os.path.abspath(__file__)), "entry.png")
    img.save(out, format="PNG", optimize=True)
    print(out, os.path.getsize(out))


if __name__ == "__main__":
    main()
