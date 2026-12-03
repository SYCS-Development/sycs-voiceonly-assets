"""minecraft.jp の紹介文の頭に載せるバナー（1600x800）を描く。

160x80 のドット絵を 10 倍に拡大し、光と題字を重ねる。
ブロックの模様も人物もここで乱数から作った自前のもので、ゲームの素材は使っていない。
使い方: python make_banner.py banner.png
"""
import math
import random
import re
import sys

from PIL import Image, ImageChops, ImageDraw, ImageFilter, ImageFont

LW, LH, K = 160, 80, 10
W, H = LW * K, LH * K
BS = 8  # 1 ブロック = 8 ドット
FONT = "C:/Windows/Fonts/NotoSansJP-VF.ttf"
rnd = random.Random(20261204)


def jitter(c, n):
    v = rnd.randint(-n, n)
    return tuple(max(0, min(255, x + v)) for x in c)


def mix(a, b, t):
    return tuple(round(a[i] + (b[i] - a[i]) * t) for i in range(3))


px = Image.new("RGB", (LW, LH))
p = px.load()
d = ImageDraw.Draw(px)

# ---- 空: 上は夜の名残りの藍、地平線は夕焼けの橙 ----
stops = [(0, (34, 40, 98)), (0.35, (92, 82, 160)), (0.62, (236, 128, 120)), (0.8, (255, 190, 120)), (1, (255, 222, 160))]
for y in range(LH):
    t = min(1, y / 58)
    for k in range(len(stops) - 1):
        if stops[k][0] <= t <= stops[k + 1][0]:
            a, b = stops[k], stops[k + 1]
            c = mix(a[1], b[1], (t - a[0]) / (b[0] - a[0]))
            break
    for x in range(LW):
        p[x, y] = c

# 星（上のほうだけ）
for _ in range(38):
    x, y = rnd.randrange(LW), rnd.randrange(0, 18)
    p[x, y] = mix(p[x, y], (255, 255, 240), rnd.choice([0.5, 0.8, 1.0]))

# 沈みかけの四角い太陽
sx, sy = 104, 40
d.rectangle([sx - 6, sy - 6, sx + 6, sy + 6], fill=(255, 236, 170))
d.rectangle([sx - 4, sy - 4, sx + 4, sy + 4], fill=(255, 250, 220))

# 四角い雲（夕日で下側が染まる）
for cx, cy, w in []:
    d.rectangle([cx + 3, cy - 1, cx + w - 4, cy], fill=(255, 214, 200))
    d.rectangle([cx, cy, cx + w, cy + 2], fill=(255, 196, 180))
    d.rectangle([cx, cy + 3, cx + w, cy + 3], fill=(226, 130, 140))

# 山を 3 段（遠いほど空の色に溶ける）
for base, lo, hi, step, col in [(34, 30, 42, 2, (150, 110, 160)), (42, 38, 48, 2, (104, 96, 140)), (48, 45, 54, 2, (66, 92, 104))]:
    h = base
    for x in range(0, LW, step):
        h = max(lo, min(hi, h + rnd.choice([-2, -2, 0, 2, 2])))
        d.rectangle([x, h, x + step - 1, LH], fill=col)


def block(bx, by, kind):
    """8x8 のブロックを 1 つ描く。模様は乱数で作る。"""
    for yy in range(BS):
        for xx in range(BS):
            if kind == "grass":
                edge = 2 + (rnd.random() < 0.5)
                c = jitter((104, 172, 64), 14) if yy < edge else jitter((134, 96, 64), 12)
            elif kind == "dirt":
                c = jitter((126, 90, 60), 12)
            elif kind == "stone":
                c = jitter((120, 120, 128), 12)
                if rnd.random() < 0.06:
                    c = (92, 92, 100)
            elif kind == "ore":
                c = jitter((120, 120, 128), 12)
                if (xx, yy) in ((2, 2), (3, 2), (5, 4), (2, 5), (3, 5), (5, 5)):
                    c = jitter((90, 220, 210), 10)
            elif kind == "gold":
                c = jitter((120, 120, 128), 12)
                if (xx, yy) in ((1, 1), (2, 1), (4, 3), (5, 3), (2, 5), (5, 6)):
                    c = jitter((250, 210, 80), 10)
            elif kind == "log":
                c = jitter((104, 76, 48), 8) if xx not in (2, 5) else jitter((80, 58, 36), 6)
            elif kind == "leaf":
                c = jitter((56, 124, 56), 18)
                if rnd.random() < 0.12:
                    c = (36, 90, 40)
                if rnd.random() < 0.03:
                    c = (250, 170, 190)  # 花のついた葉
            p[bx + xx, by + yy] = c


# ---- 手前の地面 ----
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
        if j == n - 1:
            kind = "grass"
        elif j >= n - 3:
            kind = "dirt"
        else:
            kind = rnd.choice(["stone", "stone", "stone", "ore", "gold"])
        block(i * BS, by, kind)


def ground(i):
    return LH - heights[i] * BS


# 草と花（地面の上に 1〜2 ドット）
for x in range(LW):
    gy = ground(x // BS)
    r = rnd.random()
    if r < 0.18:
        p[x, gy - 1] = jitter((84, 156, 56), 10)
    elif r < 0.24:
        p[x, gy - 1] = (70, 140, 50)
        p[x, gy - 2] = rnd.choice([(240, 70, 70), (250, 220, 70), (170, 120, 240), (255, 255, 255)])

# 木（両端）
for i in (0, 19):
    gy = ground(i)
    for k in range(3):
        block(i * BS, gy - (k + 1) * BS, "log")
    for dy, span in [(2, 2), (3, 2), (4, 1)]:
        for dx in range(-span, span + 1):
            if 0 <= i + dx < cols:
                block((i + dx) * BS, gy - (dy + 1) * BS, "leaf")

# 灯り（柵の柱にランタン）を 2 本
lamps = []
for i, off in ((8, 3), (11, 4)):
    gy = ground(i)
    x = i * BS + off
    d.rectangle([x, gy - 7, x, gy - 1], fill=(96, 70, 44))
    d.rectangle([x - 1, gy - 10, x + 1, gy - 8], fill=(60, 50, 44))
    p[x, gy - 9] = (255, 220, 120)
    lamps.append((x, gy - 9))


def person(x, gy, shirt, pants, hair, skin=(236, 190, 150), face_left=False):
    """2 ブロックより少し低い人（幅 8・高さ 15 ドット）。"""
    y = gy - 15
    d.rectangle([x + 2, y, x + 5, y + 3], fill=skin)
    d.rectangle([x + 2, y, x + 5, y], fill=hair)
    if face_left:
        p[x + 2, y + 1] = hair
    else:
        p[x + 5, y + 1] = hair
    ex = x + 2 if face_left else x + 4
    p[ex, y + 2] = (40, 40, 60)
    d.rectangle([x + 2, y + 4, x + 5, y + 9], fill=shirt)
    d.rectangle([x, y + 4, x + 1, y + 9], fill=shirt)
    d.rectangle([x + 6, y + 4, x + 7, y + 9], fill=shirt)
    d.rectangle([x, y + 9, x + 1, y + 9], fill=skin)
    d.rectangle([x + 6, y + 9, x + 7, y + 9], fill=skin)
    d.rectangle([x + 2, y + 10, x + 5, y + 14], fill=pants)
    d.line([x + 4, y + 11, x + 4, y + 14], fill=tuple(max(0, c - 30) for c in pants))


ax, bx = 4 * BS + 4, 14 * BS - 4
person(ax, ground(4), (38, 166, 154), (52, 72, 140), (70, 46, 30))
person(bx, ground(14), (240, 140, 60), (70, 70, 80), (30, 30, 36), face_left=True)

# 話している人の頭の上に、音の波のしるし
wx, wy = ax - 1, ground(4) - 24
for k, hgt in enumerate([1, 3, 5, 3, 1]):
    top_ = wy + (5 - hgt) // 2
    d.rectangle([wx + k * 2, top_, wx + k * 2, top_ + hgt - 1], fill=(255, 255, 255))
# 聞いている人の頭の上に「！」
d.rectangle([bx + 3, ground(14) - 24, bx + 4, ground(14) - 21], fill=(255, 230, 120))
d.rectangle([bx + 3, ground(14) - 19, bx + 4, ground(14) - 19], fill=(255, 230, 120))

# ---- 拡大して、光を重ねる ----
img = px.resize((W, H), Image.NEAREST).convert("RGBA")


def glow(points, color, radius, alpha):
    g = Image.new("RGBA", img.size, (0, 0, 0, 0))
    gd = ImageDraw.Draw(g)
    for x, y, r in points:
        gd.ellipse([x - r, y - r, x + r, y + r], fill=color + (alpha,))
    return g.filter(ImageFilter.GaussianBlur(radius))


# 太陽の光の輪と、斜めの光の筋
img = Image.alpha_composite(img, glow([(sx * K + 5, sy * K + 5, 160)], (255, 200, 140), 90, 120))
rays = Image.new("RGBA", img.size, (0, 0, 0, 0))
rd = ImageDraw.Draw(rays)
ox, oy = sx * K + 5, sy * K + 5
for ang in range(200, 341, 18):
    a1, a2 = math.radians(ang - 3), math.radians(ang + 3)
    rd.polygon([(ox, oy), (ox + 1400 * math.cos(a1), oy + 1400 * math.sin(a1)), (ox + 1400 * math.cos(a2), oy + 1400 * math.sin(a2))], fill=(255, 230, 180, 26))
img = Image.alpha_composite(img, rays.filter(ImageFilter.GaussianBlur(12)))

# ランタンの灯り
img = Image.alpha_composite(img, glow([(x * K + 5, y * K + 5, 60) for x, y in lamps], (255, 200, 110), 30, 130))

# 声の届く輪
ov = Image.new("RGBA", img.size, (0, 0, 0, 0))
od = ImageDraw.Draw(ov)
cx, cy = (ax + 7) * K, (ground(4) - 12) * K
for r, a in [(60, 230), (110, 180), (160, 130), (210, 80)]:
    od.arc([cx - r, cy - r, cx + r, cy + r], start=-50, end=50, fill=(255, 255, 255, a), width=8)
img = Image.alpha_composite(img, ov.filter(ImageFilter.GaussianBlur(1)))
img = Image.alpha_composite(img, glow([(cx + 110, cy, 30)], (180, 255, 240), 40, 60))

# 舞う光の粒（四角）
sp = Image.new("RGBA", img.size, (0, 0, 0, 0))
spd = ImageDraw.Draw(sp)
n = 0
while n < 40:
    x, y = rnd.randrange(30, W - 30), rnd.randrange(270, 560)
    if y > ground(min(cols - 1, x // K // BS)) * K - 30:
        continue
    n += 1
    s = rnd.choice([6, 8, 10])
    spd.rectangle([x, y, x + s, y + s], fill=rnd.choice([(255, 240, 170), (190, 255, 240)]) + (rnd.randint(110, 210),))
img = Image.alpha_composite(img, glow([], (0, 0, 0), 1, 0))
img = Image.alpha_composite(img, sp.filter(ImageFilter.GaussianBlur(4)))
img = Image.alpha_composite(img, sp)

# 周りを少し暗く（視線を真ん中へ）
vig = Image.new("L", img.size, 0)
ImageDraw.Draw(vig).ellipse([-260, -220, W + 260, H + 260], fill=255)
vig = ImageChops.invert(vig.filter(ImageFilter.GaussianBlur(160)))
dark = Image.new("RGBA", img.size, (14, 10, 36, 0))
dark.putalpha(vig.point(lambda v: int(v * 0.75)))
img = Image.alpha_composite(img, dark)


# ---- 題字 ----
def font(size, weight):
    f = ImageFont.truetype(FONT, size)
    f.set_variation_by_axes([weight])
    return f


def layout(text, f, track):
    parts = []
    for ch in re.findall(r"[!-~]+| |.", text):
        if ch == " ":
            parts.append((ch, 0, f.size // 3))
        else:
            l, _, r, _ = f.getbbox(ch)
            parts.append((ch, l, r - l))
    return parts, sum(w for _, _, w in parts) + track * (len(parts) - 1)


def draw_tight(draw, text, y, f, fill, track, stroke=0, stroke_fill=None):
    parts, w = layout(text, f, track)
    x = (W - w) / 2
    for ch, l, cw in parts:
        if ch != " ":
            draw.text((x - l, y), ch, font=f, fill=fill, stroke_width=stroke, stroke_fill=stroke_fill)
        x += cw + track
    return (W - w) / 2, w


title = "話しかけないと、はじまらない。"
tf = font(76, 900)
TY, TR = 52, 15

# 影
sh = Image.new("RGBA", img.size, (0, 0, 0, 0))
draw_tight(ImageDraw.Draw(sh), title, TY + 10, tf, (10, 8, 40, 200), TR, stroke=14, stroke_fill=(10, 8, 40, 200))
img = Image.alpha_composite(img, sh.filter(ImageFilter.GaussianBlur(10)))
# 二重の縁取り（外は金、内は濃紺）
ol = Image.new("RGBA", img.size, (0, 0, 0, 0))
draw_tight(ImageDraw.Draw(ol), title, TY, tf, (255, 210, 110, 255), TR, stroke=14, stroke_fill=(255, 210, 110, 255))
img = Image.alpha_composite(img, ol)
ol = Image.new("RGBA", img.size, (0, 0, 0, 0))
draw_tight(ImageDraw.Draw(ol), title, TY, tf, (30, 26, 70, 255), TR, stroke=9, stroke_fill=(30, 26, 70, 255))
img = Image.alpha_composite(img, ol)
# 中身は白から淡い金へのグラデーション
mask = Image.new("L", img.size, 0)
draw_tight(ImageDraw.Draw(mask), title, TY, tf, 255, TR)
grad = Image.new("RGBA", img.size)
gd = ImageDraw.Draw(grad)
for y in range(H):
    t = max(0, min(1, (y - TY - 20) / 95))
    gd.line([(0, y), (W, y)], fill=mix((255, 255, 255), (255, 226, 150), t) + (255,))
img.paste(grad, (0, 0), mask)

# ---- 下の札 ----
sub = "チャットのない、声だけのサバイバル"
sf = font(34, 700)
_, sw = layout(sub, sf, 3)
bx0, by0 = (W - sw) / 2 - 44, 186
bx1, by1 = bx0 + sw + 88, by0 + 64
band = Image.new("RGBA", img.size, (0, 0, 0, 0))
bd = ImageDraw.Draw(band)
bd.rectangle([bx0, by0, bx1, by1], fill=(22, 18, 56, 200))
bd.rectangle([bx0, by0, bx1, by1], outline=(255, 210, 110, 255), width=4)
bd.rectangle([bx0 + 8, by0 + 8, bx1 - 8, by1 - 8], outline=(255, 210, 110, 90), width=2)
for x0 in (bx0, bx1):  # 両端の菱形の飾り
    cy0 = (by0 + by1) / 2
    bd.polygon([(x0, cy0 - 14), (x0 + 14, cy0), (x0, cy0 + 14), (x0 - 14, cy0)], fill=(255, 210, 110, 255))
    bd.polygon([(x0, cy0 - 6), (x0 + 6, cy0), (x0, cy0 + 6), (x0 - 6, cy0)], fill=(22, 18, 56, 255))
img = Image.alpha_composite(img, band)
draw_tight(ImageDraw.Draw(img), sub, by0 + 8, sf, (255, 240, 200), 3)

# 外枠（ドットの額縁）
fr = ImageDraw.Draw(img)
fr.rectangle([0, 0, W - 1, H - 1], outline=(30, 24, 60), width=10)
fr.rectangle([10, 10, W - 11, H - 11], outline=(255, 210, 110), width=4)
for x0, y0 in ((10, 10), (W - 30, 10), (10, H - 30), (W - 30, H - 30)):
    fr.rectangle([x0, y0, x0 + 20, y0 + 20], fill=(255, 210, 110))
    fr.rectangle([x0 + 6, y0 + 6, x0 + 14, y0 + 14], fill=(30, 24, 60))

img.convert("RGB").save(sys.argv[1], optimize=True)
print(sys.argv[1], img.size)
