#!/usr/bin/env python3
"""AI 매일 학습 — 프리미엄 앱 아이콘 가공
생성 이미지(icon-cand2.png)에서 네온 스파크 심볼을 자동 감지·중앙 정렬해
PWA/안드로이드 런처/iOS/파비콘용 해상도별 PNG를 만든다.
"""
import os
from PIL import Image, ImageEnhance, ImageFilter, ImageChops

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SRC = os.path.join(ROOT, "icon-cand2.png")
OUT = os.path.join(ROOT, "icons")
os.makedirs(OUT, exist_ok=True)


def symbol_bbox(img):
    """밝게 빛나는 심볼 영역만 bbox로 잡는다 (초록/금색 네온)."""
    small = img.convert("RGB").resize((256, 256), Image.LANCZOS)
    px = small.load()
    minx, miny, maxx, maxy = 256, 256, 0, 0
    weight_sum = 0.0
    cx_sum = cy_sum = 0.0
    # 배경은 어둡고(<45) 채도가 낮으므로, 밝기 90 이상 픽셀을 심볼로 본다
    for y in range(256):
        for x in range(256):
            r, g, b = px[x, y]
            lum = 0.2126 * r + 0.7152 * g + 0.0722 * b
            if lum < 88:
                continue
            minx, miny = min(minx, x), min(miny, y)
            maxx, maxy = max(maxx, x), max(maxy, y)
            w = lum - 88
            weight_sum += w
            cx_sum += w * x
            cy_sum += w * y
    if maxx <= minx:
        return None
    # 256 기준 → 원본 스케일 좌표 (중심은 밝기 가중 무게중심)
    sx = img.width / 256.0
    cy = img.height / 256.0
    return (
        minx * sx, miny * cy, maxx * sx, maxy * cy,
        (cx_sum / weight_sum) * sx, (cy_sum / weight_sum) * cy,
    )


def make(src, symbol_ratio, size, rounded_ratio=None, sharpen=True):
    """symbol_ratio: 캔버스 폭 대비 심볼 크기. rounded_ratio가 있으면 모서리 둥글게."""
    x0, y0, x1, y1, cx, cy = symbol_bbox(src)
    sym = max(x1 - x0, y1 - y0)
    side = sym / symbol_ratio
    # 정사각 크롭 (심볼 무게중심 기준), 원본 경계 유지
    left = cx - side / 2
    top = cy - side / 2
    left = min(max(left, 0), src.width - side) if side <= src.width else 0
    top = min(max(top, 0), src.height - side) if side <= src.height else 0
    side = min(side, src.width, src.height)
    box = (int(left), int(top), int(left + side), int(top + side))
    crop = src.crop(box).resize((size, size), Image.LANCZOS)

    crop = ImageEnhance.Contrast(crop).enhance(1.10)
    crop = ImageEnhance.Color(crop).enhance(1.15)
    if sharpen:
        crop = crop.filter(ImageFilter.UnsharpMask(radius=1.2, percent=60, threshold=2))

    # 네온 블룸 강화 — 작은 크기(런처)에서도 심볼이 또렷하게 보이도록
    glow = crop.filter(ImageFilter.GaussianBlur(radius=max(size / 90.0, 1.2)))
    glow = ImageEnhance.Brightness(glow).enhance(1.45)
    crop = ImageChops.screen(crop, glow)
    crop = ImageEnhance.Contrast(crop).enhance(1.04)

    if rounded_ratio:
        from PIL import ImageDraw
        ss = 4
        mask = Image.new("L", (size * ss, size * ss), 0)
        ImageDraw.Draw(mask).rounded_rectangle(
            [0, 0, size * ss - 1, size * ss - 1], radius=int(size * ss * rounded_ratio), fill=255
        )
        mask = mask.resize((size, size), Image.LANCZOS)
        out = Image.new("RGBA", (size, size), (0, 0, 0, 0))
        out.paste(crop.convert("RGBA"), (0, 0), mask)
        return out
    return crop.convert("RGBA")


src = Image.open(SRC).convert("RGB")
print("source:", src.size)
print("bbox:", [round(v) for v in symbol_bbox(src)])

jobs = [
    # (파일명, 심볼 비율, 해상도, 둥글기)
    ("icon-192.png", 0.68, 192, 0.22),
    ("icon-512.png", 0.68, 512, 0.22),
    ("icon-maskable-512.png", 0.58, 512, None),   # 안전 영역(중앙 80%) 안쪽
    ("apple-touch-icon-180.png", 0.66, 180, None),  # iOS가 직접 마스킹
    ("favicon-32.png", 0.80, 32, 0.24),
]
for name, ratio, size, rad in jobs:
    img = make(src, ratio, size, rounded_ratio=rad)
    img.save(os.path.join(OUT, name), "PNG", optimize=True)
    print("wrote", name, size)
