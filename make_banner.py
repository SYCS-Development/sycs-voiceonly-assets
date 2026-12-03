"""minecraft.jp の紹介文の頭に載せるバナー（1600x800）を描く。

右に斜めから見たブロックの浮島（等角の投影）、左に文字を置く。
ブロックの模様も人物もここで乱数から作った自前のもので、ゲームの素材やロゴは使っていない。
使い方: python make_banner.py banner.png
"""
import random
import re
import sys

from PIL import Image, ImageDraw, ImageFilter, ImageFont

S = 2  # 2 倍で描いて縮める
W, H = 1600 * S, 800 * S
FONT = "C:/Windows/Fonts/NotoSansJP-VF.ttf"
rnd = random.Random(42)

A = 36 * S  # 1 ブロックの横の半分
HC = 40 * S  # 1 ブロックの高さ
OX, OY = 1150 * S, 405 * S  # 島の原点（奥の角）の画面の位置


def P(x, y, z):
    return (OX + (x - y) * A, OY + (x + y) * A / 2 - z * HC)


def shade(c, k):
    return tuple(max(0, min(255, round(v * k))) for v in c)


def jit(c, n):
    v = rnd.randint(-n, n)
    return tuple(max(0, min(255, x + v)) for x in c)


def lerp(p, q, t):
    return (p[0] + (q[0] - p[0]) * t, p[1] + (q[1] - p[1]) * t)


def night(c, lit=False):
    """夜の色にする（暗く、青く）。灯りそのものは明るいまま。"""
    if lit:
        return c
    return (round(c[0] * 0.36 + 4), round(c[1] * 0.40 + 7), round(c[2] * 0.46 + 22))


def face(draw, quad, color, k, n=4, noise=7, band=None, lit=False):
    """4 点の面を n x n に割り、升ごとに少し色を揺らして塗る（ブロックらしい模様）。
    band=(色, 行数) なら上から何行かを別の色にする（草の縁）。"""
    p0, p1, p2, p3 = quad  # p0-p1 が上の辺、p3-p2 が下の辺
    for i in range(n):
        for j in range(n):
            a0, a1 = i / n, (i + 1) / n
            b0, b1 = j / n, (j + 1) / n
            top0, top1 = lerp(p0, p1, a0), lerp(p0, p1, a1)
            bot0, bot1 = lerp(p3, p2, a0), lerp(p3, p2, a1)
            q = [lerp(top0, bot0, b0), lerp(top1, bot1, b0), lerp(top1, bot1, b1), lerp(top0, bot0, b1)]
            base = color
            if band and j < band[1] + (1 if rnd.random() < 0.35 else 0):
                base = band[0]
            draw.polygon(q, fill=night(shade(jit(base, noise), k), lit))


def cuboid(draw, x, y, z, sx, sy, sz, top, side=None, band=None, n=4, noise=7, lit=False):
    side = side or top
    t = [P(x, y, z + sz), P(x + sx, y, z + sz), P(x + sx, y + sy, z + sz), P(x, y + sy, z + sz)]
    face(draw, [t[0], t[1], t[2], t[3]], top, 1.0, n, noise, lit=lit)
    # 左の面（+y 側）
    face(draw, [P(x, y + sy, z + sz), P(x + sx, y + sy, z + sz), P(x + sx, y + sy, z), P(x, y + sy, z)], side, 0.82, n, noise, band, lit)
    # 右の面（+x 側）
    face(draw, [P(x + sx, y + sy, z + sz), P(x + sx, y, z + sz), P(x + sx, y, z), P(x + sx, y + sy, z)], side, 0.64, n, noise, band, lit)


GRASS, DIRT, STONE = (118, 182, 74), (134, 96, 66), (128, 128, 134)
LOG, LEAF, SAND, WATER = (112, 84, 54), (66, 140, 62), (222, 208, 150), (70, 140, 220)
ORE = [(90, 214, 206), (246, 206, 84)]

# ---- 島の形 ----
NX, NY = 10, 8
top = {}
for x in range(NX):
    for y in range(NY):
        h = 4
        if x <= 2 and y <= 2:
            h = 5  # 奥の小高い丘
        if x >= 7 and y <= 1:
            h = 5
        top[(x, y)] = h
pond = {(1, 5), (2, 5), (1, 6), (2, 6), (3, 6)}
for c in pond:
    top[c] = 3

blocks = []  # (x, y, z, 種類)
for (x, y), h in top.items():
    for z in range(h):
        if z == h - 1 and (x, y) not in pond:
            kind = "grass"
        elif z >= h - 2:
            kind = "dirt"
        else:
            kind = "ore" if rnd.random() < 0.12 else "stone"
        blocks.append((x, y, z, kind))
    if (x, y) in pond:
        blocks.append((x, y, h, "water"))
# 岸の砂
for c in [(0, 5), (0, 6), (1, 7), (2, 7), (3, 7), (4, 6), (3, 5), (1, 4), (2, 4)]:
    blocks = [b for b in blocks if not (b[0], b[1]) == c or b[2] != top[c] - 1]
    blocks.append((c[0], c[1], top[c] - 1, "sand"))

# 木（奥に 2 本）
trees = [(1, 1), (8, 0)]
for tx, ty in trees:
    z0 = top[(tx, ty)]
    for k in range(2):
        blocks.append((tx, ty, z0 + k, "log"))
    for dx in range(-1, 2):
        for dy in range(-1, 2):
            for dz in (2, 3):
                if dz == 3 and abs(dx) + abs(dy) == 2:
                    continue
                if (dx, dy) == (0, 0) and dz == 2:
                    continue
                if 0 <= tx + dx < NX and 0 <= ty + dy < NY:
                    blocks.append((tx + dx, ty + dy, z0 + dz, "leaf"))
    blocks.append((tx, ty, z0 + 4, "leaf"))


img = Image.new("RGB", (W, H))
bg = ImageDraw.Draw(img)
# 空: 上の青から下の白へ
for y in range(H):
    t = y / H
    bg.line([(0, y), (W, y)], fill=(round(5 + 12 * t), round(7 + 16 * t), round(20 + 32 * t)))
img = img.convert("RGBA")

# 星と月
st = Image.new("RGBA", img.size, (255, 255, 255, 0))
sd_ = ImageDraw.Draw(st)
for _ in range(160):
    x, y = rnd.randrange(W), rnd.randrange(int(H * 0.75))
    r = rnd.choice([1, 1, 2, 2, 3]) * S
    sd_.rectangle([x, y, x + r, y + r], fill=(255, 255, 255, rnd.randint(60, 200)))
img = Image.alpha_composite(img, st)
mx, my = 860 * S, 120 * S
mg = Image.new("RGBA", img.size, (200, 220, 255, 0))
ImageDraw.Draw(mg).ellipse([mx - 140 * S, my - 140 * S, mx + 140 * S, my + 140 * S], fill=(200, 220, 255, 34))
img = Image.alpha_composite(img, mg.filter(ImageFilter.GaussianBlur(50 * S)))
md = ImageDraw.Draw(img)
md.rectangle([mx - 30 * S, my - 30 * S, mx + 30 * S, my + 30 * S], fill=(214, 222, 240))
for ox_, oy_, s_ in [(-14, -10, 12), (10, 8, 10), (-4, 16, 6)]:
    md.rectangle([mx + ox_ * S, my + oy_ * S, mx + (ox_ + s_) * S, my + (oy_ + s_) * S], fill=(184, 194, 220))

# やわらかい雲
cl = Image.new("RGBA", img.size, (255, 255, 255, 0))
cd = ImageDraw.Draw(cl)
for cx, cy, rx, ry in [(560, 620, 260, 46), (1480, 170, 200, 36), (900, 700, 320, 40), (240, 180, 180, 30)]:
    cd.ellipse([(cx - rx) * S, (cy - ry) * S, (cx + rx) * S, (cy + ry) * S], fill=(70, 86, 140, 28))
img = Image.alpha_composite(img, cl.filter(ImageFilter.GaussianBlur(24 * S)))

# 島の下の影
shd = Image.new("RGBA", img.size, (0, 0, 12, 0))
sx0, sy0 = P(NX / 2, NY / 2, -4)
ImageDraw.Draw(shd).ellipse([sx0 - 420 * S, sy0 - 40 * S, sx0 + 420 * S, sy0 + 70 * S], fill=(0, 0, 12, 120))
img = Image.alpha_composite(img, shd.filter(ImageFilter.GaussianBlur(40 * S)))

d = ImageDraw.Draw(img)

# 人（小さな直方体の組み合わせ）
people = []
groups = []


def person(x, y, shirt, pants, hair, skin=(232, 188, 150), face="x"):
    z = top[(int(x), int(y))]
    w = 0.5
    # 描く順がそのまま重なりになる: 奥の腕 → 脚 → 胴 → 手前の腕 → 頭 → 髪
    arm = tuple(max(0, c - 18) for c in shirt)
    parts = [
        (x + 0.05, y + 0.38, z + 0.75, 0.2, 0.24, 0.7, arm),     # 奥（-x 側）の腕
        (x + 0.25, y + 0.38, z, 0.5, 0.24, 0.7, pants),          # 脚
        (x + 0.25, y + 0.38, z + 0.7, 0.5, 0.24, 0.75, shirt),   # 胴
        (x + 0.75, y + 0.38, z + 0.75, 0.2, 0.24, 0.7, arm),     # 手前（+x 側）の腕
        (x + 0.25, y + 0.25, z + 1.45, 0.5, 0.5, 0.45, skin),    # 頭
        (x + 0.23, y + 0.23, z + 1.84, 0.54, 0.54, 0.1, hair),   # 髪
    ]
    eye = (30, 30, 44)
    for e in (0.33, 0.57):  # 目（向いている側の面に 2 つ）
        if face == "x":
            parts.append((x + 0.75, y + e, z + 1.64, 0.01, 0.09, 0.09, eye))
        else:
            parts.append((x + e, y + 0.75, z + 1.64, 0.09, 0.01, 0.09, eye))
    groups.append((x + y + 1.0, z, ("group", parts)))
    return P(x + 0.5, y + 0.5, z + 2.1)


# 描く順: 奥（x+y が小さい）から、同じなら下から
order = {"stone": STONE, "dirt": DIRT, "grass": GRASS, "sand": SAND, "log": LOG, "leaf": LEAF}
items = []
for x, y, z, kind in blocks:
    items.append((x + y, z, ("block", x, y, z, kind)))
head_a = person(5, 5, (40, 160, 150), (54, 70, 136), (74, 50, 34))
head_b = person(7, 3, (236, 140, 64), (70, 70, 84), (36, 34, 40), face="y")
# 花（細い茎と小さな花びら）
for fx, fy, col in [(6.2, 6.4, (250, 214, 70)), (8.4, 5.2, (176, 120, 240)), (3.6, 3.6, (255, 255, 255)), (7.6, 6.7, (240, 80, 80)), (2.6, 3.3, (250, 214, 70))]:
    z = top[(int(fx), int(fy))]
    people.append((fx, fy, z, 0.08, 0.08, 0.35, (70, 140, 50)))
    people.append((fx - 0.06, fy - 0.06, z + 0.35, 0.2, 0.2, 0.14, col))
# 灯りの柱（上にランタン）
lamps = []
for lx, ly in [(8, 1), (3, 2), (8, 6)]:
    z = top[(lx, ly)]
    people.append((lx + 0.45, ly + 0.45, z, 0.1, 0.1, 1.1, LOG))
    people.append((lx + 0.33, ly + 0.33, z + 1.1, 0.34, 0.34, 0.34, (255, 214, 130), "lit"))
    lamps.append(P(lx + 0.5, ly + 0.5, z + 1.27))
for prt in people:
    x, y, z = prt[0], prt[1], prt[2]
    items.append((x + y + 0.6, z, ("part",) + prt))
items.extend(groups)
items.sort(key=lambda it: (it[0], it[1]))

water_faces = []
for _, _, it in items:
    if it[0] == "block":
        _, x, y, z, kind = it
        if kind == "water":
            cuboid(d, x, y, z, 1, 1, 0.85, WATER, shade(WATER, 0.9), noise=4)
            continue
        if kind == "grass":
            cuboid(d, x, y, z, 1, 1, 1, GRASS, DIRT, band=(GRASS, 1))
        elif kind == "ore":
            cuboid(d, x, y, z, 1, 1, 1, STONE, STONE)
            c = rnd.choice(ORE)
            for fx in (0.3, 0.62):
                q = P(x + 1, y + fx, z + 0.6 - fx * 0.3)
                d.rectangle([q[0] - 5 * S, q[1] - 5 * S, q[0] + 5 * S, q[1] + 5 * S], fill=night(shade(c, 0.9)))
        elif kind == "leaf":
            cuboid(d, x, y, z, 1, 1, 1, LEAF, LEAF, noise=14)
        else:
            cuboid(d, x, y, z, 1, 1, 1, order[kind], order[kind])
    elif it[0] == "group":
        for x, y, z, sx, sy, sz, col in it[1]:
            cuboid(d, x, y, z, sx, sy, sz, col, col, n=1, noise=0)
    else:
        _, x, y, z, sx, sy, sz, col = it[:8]
        lit = len(it) > 8
        cuboid(d, x, y, z, sx, sy, sz, col, shade(col, 1.1) if lit else col, n=1, noise=0, lit=lit)

# 灯りの光（暖色）と、足もとの明るみ
gl = Image.new("RGBA", img.size, (255, 190, 100, 0))
gld = ImageDraw.Draw(gl)
for lx, ly in lamps:
    gld.ellipse([lx - 150 * S, ly - 110 * S, lx + 150 * S, ly + 150 * S], fill=(255, 180, 90, 60))
    gld.ellipse([lx - 50 * S, ly - 50 * S, lx + 50 * S, ly + 50 * S], fill=(255, 200, 130, 100))
img = Image.alpha_composite(img, gl.filter(ImageFilter.GaussianBlur(34 * S)))
d = ImageDraw.Draw(img)

# 声: 話している人から、聞いている人のほうへ広がる弧
vo = Image.new("RGBA", img.size, (0, 0, 0, 0))
vd = ImageDraw.Draw(vo)
cx, cy = head_a
for r, a in [(46, 255), (72, 200), (98, 140)]:
    rr = r * S
    vd.arc([cx - rr, cy - rr, cx + rr, cy + rr], start=-45, end=15, fill=(255, 255, 255, a), width=5 * S)
img = Image.alpha_composite(img, vo.filter(ImageFilter.GaussianBlur(6 * S)))
img = Image.alpha_composite(img, vo)


# ---- 文字（左側） ----
def font(size, weight):
    f = ImageFont.truetype(FONT, size * S)
    f.set_variation_by_axes([weight])
    return f


def put(draw, text, x, y, f, fill, track=0):
    """和文は墨の幅で詰め、英数字はひとかたまりで置く。"""
    for ch in re.findall(r"[!-~]+| |.", text):
        if ch == " ":
            x += f.size // 3
            continue
        l, _, r, _ = f.getbbox(ch)
        draw.text((x - l, y), ch, font=f, fill=fill)
        x += (r - l) + track
    return x


d = ImageDraw.Draw(img)
LX = 96 * S
NAVY = (22, 30, 58)
WHITE = (236, 240, 252)
put(d, "SURVIVAL  ·  VOICE CHAT ONLY  ·  26.3", LX, 214 * S, font(20, 700), (140, 196, 255), 0)
tf = font(76, 900)
put(d, "話しかけないと、", LX, 252 * S, tf, WHITE, 2 * S)
put(d, "はじまらない。", LX, 352 * S, tf, WHITE, 2 * S)
bf = font(26, 500)
put(d, "チャットのない、声だけのサバイバル。", LX, 478 * S, bf, (158, 168, 198), 1 * S)
put(d, "近くにいる人の声だけが聞こえます。", LX, 520 * S, bf, (158, 168, 198), 1 * S)
# 接続先の札
af = font(24, 700)
addr = "mc.kawasaki-n3t.f5.si"
aw = d.textlength(addr, font=af)
d.rounded_rectangle([LX, 590 * S, LX + aw + 48 * S, 646 * S], radius=28 * S, fill=WHITE)
d.text((LX + 24 * S, 600 * S), addr, font=af, fill=NAVY)

img = img.resize((W // S, H // S), Image.LANCZOS).convert("RGB")
img.save(sys.argv[1], optimize=True)
print(sys.argv[1], img.size)
