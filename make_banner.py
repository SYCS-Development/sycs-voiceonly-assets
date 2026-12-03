"""minecraft.jp の紹介文の頭に載せるバナー（1600x800）を描く。

160x80 のドット絵を 10 倍に拡大し、その上に題字を重ねる。
ブロックの模様も人物もここで乱数から作った自前のもので、ゲームの素材は使っていない。
使い方: python make_banner.py banner.png
"""
import random
import re
import sys

from PIL import Image, ImageDraw, ImageFilter, ImageFont

LW, LH, K = 160, 80, 10  # ドット絵の大きさと拡大率
W, H = LW * K, LH * K
BS = 8  # 1 ブロック = 8 ドット
FONT = "C:/Windows/Fonts/NotoSansJP-VF.ttf"
rnd = random.Random(20261204)


def jitter(c, n):
    v = rnd.randint(-n, n)
    return tuple(max(0, min(255, x + v)) for x in c)


px = Image.new("RGB", (LW, LH))
p = px.load()

# 空: 上は濃い青、地平線に向かって白っぽく
top, hor = (86, 156, 236), (186, 222, 250)
for y in range(LH):
    t = min(1, y / 55)
    c = tuple(round(top[i] + (hor[i] - top[i]) * t) for i in range(3))
    for x in range(LW):
        p[x, y] = c

d = ImageDraw.Draw(px)

# 四角い雲
for cx, cy, w in [(6, 5, 16), (70, 3, 12), (128, 7, 20)]:
    d.rectangle([cx, cy, cx + w, cy + 2], fill=(250, 252, 255))
    d.rectangle([cx + 3, cy - 1, cx + w - 4, cy], fill=(250, 252, 255))
    d.rectangle([cx, cy + 3, cx + w, cy + 3], fill=(222, 232, 245))

# 遠くの山（青みの段々）
h = 40
for x in range(0, LW, 2):
    h = max(34, min(46, h + rnd.choice([-2, -2, 0, 2, 2])))
    d.rectangle([x, h, x + 1, LH], fill=(122, 170, 176))
h = 46
for x in range(0, LW, 2):
    h = max(42, min(52, h + rnd.choice([-2, 0, 0, 2])))
    d.rectangle([x, h, x + 1, LH], fill=(96, 150, 128))


def block(bx, by, kind):
    """8x8 のブロックを 1 つ描く。模様は乱数で作る。"""
    for yy in range(BS):
        for xx in range(BS):
            if kind == "grass":
                edge = 2 + (rnd.random() < 0.5)
                c = jitter((96, 168, 62), 14) if yy < edge else jitter((134, 96, 64), 12)
            elif kind == "dirt":
                c = jitter((134, 96, 64), 12)
            elif kind == "stone":
                c = jitter((128, 128, 132), 12)
                if rnd.random() < 0.06:
                    c = (98, 98, 104)
            elif kind == "log":
                c = jitter((108, 80, 50), 8) if xx not in (2, 5) else jitter((84, 62, 38), 6)
            elif kind == "leaf":
                c = jitter((58, 128, 50), 18)
                if rnd.random() < 0.12:
                    c = (40, 96, 36)
            p[bx + xx, by + yy] = c


# 手前の地面（列ごとの高さをブロック単位で）
cols = LW // BS
heights = []
hh = 4
for i in range(cols):
    hh = max(3, min(5, hh + rnd.choice([-1, 0, 0, 0, 1])))
    heights.append(hh)
heights[3:7] = [4, 4, 4, 4]
heights[12:16] = [4, 4, 4, 4]
for i, n in enumerate(heights):
    for j in range(n):
        by = LH - (j + 1) * BS
        kind = "grass" if j == n - 1 else ("dirt" if j >= n - 3 else "stone")
        block(i * BS, by, kind)


def ground(i):
    return LH - heights[i] * BS


# 木
for i in (0, 19):
    gy = ground(i)
    for k in range(3):
        block(i * BS, gy - (k + 1) * BS, "log")
    for dy, span in [(2, 2), (3, 2), (4, 1)]:
        for dx in range(-span, span + 1):
            if 0 <= i + dx < cols:
                block((i + dx) * BS, gy - (dy + 1) * BS, "leaf")


def person(x, gy, shirt, pants, hair, skin=(236, 190, 150), face_left=False):
    """2 ブロックより少し低い人（幅 8・高さ 15 ドット）。"""
    y = gy - 15
    d.rectangle([x + 2, y, x + 5, y + 3], fill=skin)  # 頭
    d.rectangle([x + 2, y, x + 5, y], fill=hair)
    ex = x + 2 if face_left else x + 4
    p[ex, y + 2] = (40, 40, 60)
    d.rectangle([x + 2, y + 4, x + 5, y + 9], fill=shirt)  # 胴
    d.rectangle([x, y + 4, x + 1, y + 9], fill=shirt)  # 腕
    d.rectangle([x + 6, y + 4, x + 7, y + 9], fill=shirt)
    d.rectangle([x, y + 9, x + 1, y + 9], fill=skin)
    d.rectangle([x + 6, y + 9, x + 7, y + 9], fill=skin)
    d.rectangle([x + 2, y + 10, x + 5, y + 14], fill=pants)  # 脚
    d.line([x + 4, y + 11, x + 4, y + 14], fill=tuple(max(0, c - 30) for c in pants))


ax, bx = 4 * BS + 4, 14 * BS - 4
person(ax, ground(4), (38, 166, 154), (52, 72, 140), (70, 46, 30))
person(bx, ground(14), (240, 140, 60), (70, 70, 80), (30, 30, 36), face_left=True)

# 話している側の頭の上に、音の波のしるし
wx, wy = ax - 1, ground(4) - 24
for k, hgt in enumerate([1, 3, 5, 3, 1]):
    top_ = wy + (5 - hgt) // 2
    d.rectangle([wx + k * 2, top_, wx + k * 2, top_ + hgt - 1], fill=(255, 255, 255))

# ドット絵を拡大
img = px.resize((W, H), Image.NEAREST).convert("RGBA")

# 声の届く輪（拡大後に、点線の円で）
ov = Image.new("RGBA", img.size, (0, 0, 0, 0))
od = ImageDraw.Draw(ov)
cx, cy = (ax + 7) * K, (ground(4) - 12) * K
for r, a in [(60, 220), (110, 170), (160, 120)]:
    od.arc([cx - r, cy - r, cx + r, cy + r], start=-50, end=50, fill=(255, 255, 255, a), width=8)
img = Image.alpha_composite(img, ov)

# 題字: 上の空に、黒い縁取りで
def font(size, weight):
    f = ImageFont.truetype(FONT, size)
    f.set_variation_by_axes([weight])
    return f


def tight_width(text, f, track):
    parts = re.findall(r"[!-~]+| |.", text)
    widths = []
    for ch in parts:
        if ch == " ":
            widths.append((ch, 0, f.size // 3))
        else:
            l, _, r, _ = f.getbbox(ch)
            widths.append((ch, l, r - l))
    return widths, sum(w for _, _, w in widths) + track * (len(widths) - 1)


def draw_tight(draw, text, y, f, fill, track, stroke=0, stroke_fill=None):
    parts, w = tight_width(text, f, track)
    x = (W - w) / 2
    for ch, l, cw in parts:
        if ch != " ":
            draw.text((x - l, y), ch, font=f, fill=fill, stroke_width=stroke, stroke_fill=stroke_fill)
        x += cw + track
    return w


title = "話しかけないと、はじまらない。"
tf = font(78, 900)
sh = Image.new("RGBA", img.size, (0, 0, 0, 0))
draw_tight(ImageDraw.Draw(sh), title, 56 + 8, tf, (20, 30, 60, 170), 8, stroke=10, stroke_fill=(20, 30, 60, 170))
sh = sh.filter(ImageFilter.GaussianBlur(6))
img = Image.alpha_composite(img, sh)
td = ImageDraw.Draw(img)
draw_tight(td, title, 56, tf, (255, 255, 255), 8, stroke=8, stroke_fill=(34, 44, 78))

# 下の帯: 半透明の黒い札にサブの文
sub = "チャットのない、声だけのサバイバル"
sf = font(34, 700)
_, sw = tight_width(sub, sf, 2)
band = Image.new("RGBA", img.size, (0, 0, 0, 0))
bd = ImageDraw.Draw(band)
bx0, by0 = (W - sw) / 2 - 28, 180
bd.rounded_rectangle([bx0, by0, bx0 + sw + 56, by0 + 62], radius=10, fill=(16, 24, 48, 150))
img = Image.alpha_composite(img, band)
draw_tight(ImageDraw.Draw(img), sub, by0 + 6, sf, (186, 246, 226), 2)

img.convert("RGB").save(sys.argv[1], optimize=True)
print(sys.argv[1], img.size)
