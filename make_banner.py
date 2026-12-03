"""minecraft.jp の紹介文の頭に載せるバナー（1600x800）を描く。"""
import math
import random
import sys

from PIL import Image, ImageDraw, ImageFilter, ImageFont

W, H = 1600, 800
S = 2  # 2 倍で描いて縮める（線のギザギザを消す）
FONT = "C:/Windows/Fonts/NotoSansJP-VF.ttf"
out = sys.argv[1]


def font(size, weight):
    f = ImageFont.truetype(FONT, size * S)
    f.set_variation_by_axes([weight])
    return f


def lerp(a, b, t):
    return tuple(round(a[i] + (b[i] - a[i]) * t) for i in range(3))


img = Image.new("RGB", (W * S, H * S))
d = ImageDraw.Draw(img)

# 背景: 左上の深い青緑から右下の藍へ
c1, c2 = (8, 46, 52), (24, 20, 58)
for y in range(H * S):
    for_x = None
    d.line([(0, y), (W * S, y)], fill=lerp(c1, c2, y / (H * S)))
grad = Image.new("RGB", (W * S, H * S))
gd = ImageDraw.Draw(grad)
for x in range(W * S):
    gd.line([(x, 0), (x, H * S)], fill=lerp((0, 0, 0), (30, 10, 40), x / (W * S)))
img = Image.blend(img, Image.composite(grad, img, Image.new("L", (W * S, H * S), 255)), 0.35)
d = ImageDraw.Draw(img, "RGBA")

# 足もとの地形: ブロックの段々（ごく薄く）
rnd = random.Random(7)
bs = 40 * S
h = 4
for i in range(W * S // bs + 1):
    h = max(2, min(6, h + rnd.choice([-1, 0, 0, 1])))
    for j in range(h):
        y0 = H * S - (j + 1) * bs
        a = 34 if j == h - 1 else 20
        d.rectangle([i * bs, y0, (i + 1) * bs - 2 * S, y0 + bs - 2 * S], fill=(120, 220, 200, a))

# 声の届く輪: 中央やや上から広がる同心円
cx, cy = W * S // 2, int(H * S * 0.40)
glow = Image.new("RGBA", img.size, (0, 0, 0, 0))
g = ImageDraw.Draw(glow)
for k, r in enumerate([150, 250, 360, 480, 610]):
    a = max(18, 120 - k * 24)
    rr = r * S
    g.ellipse([cx - rr, cy - rr, cx + rr, cy + rr], outline=(110, 231, 208, a), width=3 * S)
img.paste(Image.alpha_composite(img.convert("RGBA"), glow).convert("RGB"))
d = ImageDraw.Draw(img, "RGBA")

# 音の波（丸い棒）
bars = [0.25, 0.45, 0.7, 1.0, 0.8, 0.55, 0.9, 0.6, 0.35]
bw, gap, hmax = 18 * S, 14 * S, 120 * S
total = len(bars) * bw + (len(bars) - 1) * gap
x = cx - total // 2
for v in bars:
    hh = int(hmax * v)
    d.rounded_rectangle([x, cy - hh // 2, x + bw, cy + hh // 2], radius=bw // 2, fill=(236, 253, 248, 255))
    x += bw + gap

# 題字（libraqm が無く palt が効かないので、字ごとに墨の幅で詰めて並べる）
def tight(draw, text, y, f, fill, track):
    import re
    parts = []
    for ch in re.findall(r"[!-~]+| |.", text):
        if ch == " ":
            parts.append((ch, 0, f.size // 3))
            continue
        l, _, r, _ = f.getbbox(ch)
        parts.append((ch, l, r - l))
    w = sum(p[2] for p in parts) + track * (len(parts) - 1)
    x = (W * S - w) / 2
    for ch, l, cw in parts:
        if ch != " ":
            draw.text((x - l, y), ch, font=f, fill=fill)
        x += cw + track

title = "話しかけないと、はじまらない。"
tf = font(84, 800)
shadow = Image.new("RGBA", img.size, (0, 0, 0, 0))
tight(ImageDraw.Draw(shadow), title, 566 * S, tf, (0, 0, 0, 150), 1 * S)
shadow = shadow.filter(ImageFilter.GaussianBlur(10 * S))
img = Image.alpha_composite(img.convert("RGBA"), shadow).convert("RGB")
d = ImageDraw.Draw(img, "RGBA")
tight(d, title, 560 * S, tf, (255, 255, 255), 1 * S)
tight(d, "声だけのサバイバル  SYCS-Voiceonly", 690 * S, font(30, 500), (160, 236, 220), 2 * S)

img = img.resize((W, H), Image.LANCZOS)
img.save(out, optimize=True)
print(out, img.size)
