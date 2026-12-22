#!/usr/bin/env python3
"""生成烟火新年图标（网页 PWA + 安卓 mipmap）。只依赖 Pillow，不依赖额外字体。"""
import math
import random
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont, ImageFilter

ROOT = Path(__file__).resolve().parent.parent


def load_font(size):
    """优先用系统里的粗体数字字体，找不到就用 Pillow 内置字体。"""
    candidates = [
        "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
        "/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf",
        "/System/Library/Fonts/Supplemental/Arial Bold.ttf",
    ]
    for p in candidates:
        if Path(p).exists():
            try:
                return ImageFont.truetype(p, size)
            except Exception:
                pass
    try:
        return ImageFont.load_default(size=size)
    except Exception:
        return ImageFont.load_default()


def make_icon(size=512):
    S = size * 4  # 超采样
    img = Image.new("RGB", (S, S), "#2a0508")
    px = img.load()
    # 背景渐变 + 中心暖光
    for y in range(S):
        for x in range(S):
            dx = (x - S * 0.5) / (S * 0.5)
            dy = (y - S * 0.42) / (S * 0.5)
            d = max(0.0, 1.0 - (dx * dx + dy * dy) ** 0.5)
            r = int(58 + 150 * d + 40 * (y / S))
            g = int(10 + 36 * d + 10 * (y / S))
            b = int(14 + 24 * d + 8 * (y / S))
            px[x, y] = (min(r, 255), min(g, 255), min(b, 255))
    draw = ImageDraw.Draw(img, "RGBA")

    # 金色圆环
    pad = int(S * 0.075)
    for i, (w, a) in enumerate([(int(S * 0.018), 220), (int(S * 0.006), 120)]):
        o = pad + i * int(S * 0.028)
        draw.ellipse((o, o, S - o, S - o), outline=(255, 209, 102, a), width=w)

    # 上方烟花
    random.seed(2027)
    cx0, cy0 = S * 0.5, S * 0.33
    for burst_i in range(3):
        bx = cx0 + (burst_i - 1) * S * 0.2
        by = cy0 - (0 if burst_i == 1 else S * 0.05)
        base_col = [(255, 209, 102), (255, 120, 90), (255, 235, 180)][burst_i]
        n = 13
        for k in range(n):
            ang = math.pi * 2 * k / n + burst_i * 0.4
            r1 = S * 0.022
            r2 = S * (0.085 + random.random() * 0.045)
            x1, y1 = bx + math.cos(ang) * r1, by + math.sin(ang) * r1
            x2, y2 = bx + math.cos(ang) * r2, by + math.sin(ang) * r2
            draw.line((x1, y1, x2, y2), fill=base_col + (215,), width=max(2, int(S * 0.007)))
            rr = S * 0.008
            draw.ellipse((x2 - rr, y2 - rr, x2 + rr, y2 + rr), fill=(255, 245, 220, 235))
        rr = S * 0.014
        draw.ellipse((bx - rr, by - rr, bx + rr, by + rr), fill=(255, 245, 220, 240))

    # 主体 2027
    font = load_font(int(S * 0.24))
    text = "2027"
    cx, cy = S * 0.5, S * 0.64
    shadow = Image.new("RGBA", (S, S), (0, 0, 0, 0))
    ImageDraw.Draw(shadow).text((cx + S * 0.01, cy + S * 0.012), text, font=font, fill=(0, 0, 0, 160), anchor="mm")
    img = Image.alpha_composite(img.convert("RGBA"), shadow.filter(ImageFilter.GaussianBlur(S * 0.012)))
    draw = ImageDraw.Draw(img)
    draw.text((cx, cy), text, font=font, fill=(255, 216, 120, 255), anchor="mm")

    # 底部小字 NEW YEAR
    f2 = load_font(int(S * 0.052))
    draw.text((S * 0.5, S * 0.83), "NEW YEAR", font=f2, fill=(255, 233, 190, 220), anchor="mm")

    return img.resize((size, size), Image.LANCZOS).convert("RGB")


if __name__ == "__main__":
    icon512 = make_icon(512)
    web_icons = ROOT / "web" / "icons"
    web_icons.mkdir(parents=True, exist_ok=True)
    icon512.save(web_icons / "icon-512.png")
    icon512.resize((192, 192), Image.LANCZOS).save(web_icons / "icon-192.png")
    icon512.resize((180, 180), Image.LANCZOS).save(web_icons / "icon-180.png")
    res = ROOT / "android" / "app" / "src" / "main" / "res"
    for folder, sz in [("mdpi", 48), ("hdpi", 72), ("xhdpi", 96), ("xxhdpi", 144), ("xxxhdpi", 192)]:
        d = res / ("mipmap-" + folder)
        d.mkdir(parents=True, exist_ok=True)
        icon512.resize((sz, sz), Image.LANCZOS).save(d / "ic_launcher.png")
    print("icons done")
